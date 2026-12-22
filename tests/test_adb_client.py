"""Cliente ADB: varias lecturas en una sola ida y vuelta, contra la tele simulada."""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import FakeTv

from tvopt.platforms.android import adb as client
from tvopt.platforms.android.adb import Adb, AdbError, build_script, split_sections


def test_build_and_split_round_trip() -> None:
    script = build_script({"a": "getprop x", "b.c": "echo 2"})
    assert script == "echo ==a==; getprop x; echo ==b.c==; echo 2"
    assert split_sections("ruido\n==a==\nuno\n==b.c==\ndos\ntres\n") == {"a": "uno", "b.c": "dos\ntres"}


def test_rejects_unsafe_names_and_serials() -> None:
    with pytest.raises(ValueError):
        build_script({"a; rm": "x"})
    with pytest.raises(ValueError):
        Adb("tele; rm -rf /")


def test_batch_reads_everything_in_one_call(fake_tv: FakeTv) -> None:
    adb = Adb("fake:5555")
    adb.connect()
    got = adb.batch({"brand": "getprop ro.product.brand", "model": "getprop ro.product.model"})
    assert got == {"brand": "FakeBrand", "model": "Fake TV"}


def test_unauthorized_warns_once_then_fails(fake_tv: FakeTv) -> None:
    (fake_tv.tv / "state").write_text("unauthorized\n", encoding="utf-8")
    warnings: list[str] = []
    adb = Adb("fake:5555", wait_secs=2, warn=warnings.append)
    with pytest.raises(AdbError):
        adb.connect()
    assert len(warnings) == 1
    assert "Permitir" in warnings[0]


class _Clock:
    """Reloj de mentira: sleep y cada llamada a adb solo hacen avanzar el tiempo."""

    def __init__(self) -> None:
        self.now = 0.0

    def monotonic(self) -> float:
        return self.now

    def sleep(self, secs: float) -> None:
        self.now += secs


def _slow_adb(
    monkeypatch: pytest.MonkeyPatch, adb: Adb, takes: Callable[[list[str], int], tuple[float, str]]
) -> tuple[_Clock, list[list[str]]]:
    """_run de mentira con reloj de mentira: takes(args, n.º de llamada) da (segundos, salida); si tarda más que su
    timeout, el reloj avanza el timeout y salta AdbTimeout, como el de verdad."""
    clock, calls = _Clock(), list[list[str]]()
    monkeypatch.setattr(client.time, "monotonic", clock.monotonic)
    monkeypatch.setattr(client.time, "sleep", clock.sleep)

    def run(args: list[str], timeout: float, data: str | None = None) -> subprocess.CompletedProcess[str]:
        calls.append(args)
        secs, out = takes(args, len(calls))
        if secs > timeout:
            clock.now += timeout
            raise client.AdbTimeout(f"no respondió en {timeout:.0f} s")
        clock.now += secs
        return subprocess.CompletedProcess(args, 0, out, "")

    monkeypatch.setattr(adb, "_run", run)
    return clock, calls


def test_tv_off_gives_up_at_the_deadline_naming_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tele apagada: cada «adb connect» tarda 21 s y el último se corta antes; el final dice el plazo entero."""
    said: list[str] = []
    adb = Adb("10.0.0.9:5555", wait_secs=60, info=said.append, warn=said.append)
    clock, _ = _slow_adb(
        monkeypatch, adb, lambda args, _n: (21.0, "failed") if args[0] == "connect" else (0.0, "error: not found")
    )
    with pytest.raises(AdbError) as got:
        adb.connect()
    assert type(got.value) is AdbError, "el error del plazo, no el de la última llamada"
    assert "10.0.0.9:5555 en 60 s" in str(got.value) and "14" not in str(got.value)
    assert clock.now <= 60 + 2 * 5, "como mucho el plazo y el mínimo de 5 s de las dos últimas llamadas"
    assert len(said) == 1 and "10.0.0.9:5555" in said[0] and "60" in said[0]


def test_a_timed_out_call_is_retried_until_the_deadline(monkeypatch: pytest.MonkeyPatch) -> None:
    """Un «adb connect» que no termina a tiempo es «sin respuesta», no el final: se reintenta."""
    adb = Adb("10.0.0.9:5555", wait_secs=60, info=lambda _m: None)
    _clock, calls = _slow_adb(
        monkeypatch, adb, lambda args, n: (40.0 if n == 1 else 0.1, "device" if args[0] == "-s" else "connected")
    )
    adb.connect()
    assert [c[0] for c in calls] == ["connect", "connect", "-s"]


def test_missing_adb_fails_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = _Clock()
    monkeypatch.setattr(client.time, "monotonic", clock.monotonic)
    monkeypatch.setattr(client.time, "sleep", clock.sleep)
    adb = Adb("10.0.0.9:5555", command=["tvopt-no-existe-adb"], wait_secs=60, info=lambda _m: None)
    with pytest.raises(AdbError, match="No encuentro adb"):
        adb.connect()
    assert clock.now == 0


def test_long_path_is_staged_in_a_short_temp_copy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """En Windows, adb.exe no abre rutas de más de 260 caracteres: se sube una copia desde la carpeta temporal."""
    monkeypatch.setattr(client.sys, "platform", "win32")
    deep = tmp_path / ("x" * 120) / ("y" * 120)
    deep.mkdir(parents=True)
    local = deep / "apply.remote.sh"
    local.write_text("echo hola\n", encoding="utf-8")
    with client._short_path(local) as path:  # pyright: ignore[reportPrivateUsage]
        assert path != local
        assert len(str(path)) < len(str(local))
        assert path.read_text(encoding="utf-8") == "echo hola\n"
        staged = path
    assert not staged.exists()
    short = tmp_path / "a.sh"
    short.write_text("", encoding="utf-8")
    with client._short_path(short) as path:  # pyright: ignore[reportPrivateUsage]
        assert path == short
