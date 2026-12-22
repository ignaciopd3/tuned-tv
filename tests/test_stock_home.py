"""Quitar el inicio de serie y volver: nunca se queda la tele sin un Home que funcione."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import pytest

from tvopt import cli
from tvopt.commands import adb as passthrough
from tvopt.core.log import Fail, Log
from tvopt.features import stock_home
from tvopt.features.launcher import device
from tvopt.features.launcher.device import LAUNCHER
from tvopt.platforms.android.adb import Adb

STOCK = "com.stock/.Home"
WIZARD = "com.wizard/.Recovery"


class FakeTv:
    """Home lo resuelve el primer inicio activo de la lista, como hace Android por prioridad."""

    def __init__(self, homes: list[str], installed: bool = True) -> None:
        self.homes, self.installed, self.disabled = homes, installed, set[str]()

    def shell(self, script: str, timeout: float = 120) -> str:
        out = ""
        for cmd in script.split("; "):
            words = cmd.split()
            if cmd.startswith("pm path"):
                out += "package:/data/app\n" if self.installed else ""
            elif cmd.startswith("pm disable-user"):
                self.disabled.add(words[-1])
            elif cmd.startswith("pm enable"):
                self.disabled.discard(words[-1])
            elif cmd.startswith("pm uninstall"):
                self.installed = False
                out += "Success\n"
            elif cmd.startswith("pm list packages -d"):
                out += "".join(f"package:{p}\n" for p in self.disabled)
            elif cmd.startswith("cmd package query-activities"):
                out += "".join(f"  {h}\n" for h in self.homes if h.split("/")[0] not in self.disabled)
            elif cmd.startswith("cmd package resolve-activity"):
                live = [h for h in self.homes if h.split("/")[0] not in self.disabled]
                out += f"priority=0\n{live[0]}\n" if live else "No activity found\n"
        return out


def _adb(tv: FakeTv) -> Adb:
    return cast("Adb", tv)


def test_off_and_on(tmp_path: Path) -> None:
    tv, memory = FakeTv([STOCK, f"{LAUNCHER}/.MainActivity"]), tmp_path / "d" / "stock_home.txt"
    stock_home.off(_adb(tv), memory, Log())
    assert tv.disabled == {"com.stock"}
    stock_home.off(_adb(tv), memory, Log())  # otra vez: no cambia nada ni olvida cuál era
    assert memory.read_text(encoding="utf-8").strip() == STOCK
    stock_home.on(_adb(tv), memory, Log())
    assert not tv.disabled


def test_if_another_app_takes_home_the_stock_one_comes_back(tmp_path: Path) -> None:
    tv = FakeTv([STOCK, WIZARD, f"{LAUNCHER}/.MainActivity"])
    with pytest.raises(Fail, match=r"com\.wizard"):
        stock_home.off(_adb(tv), tmp_path / "m", Log())
    assert not tv.disabled


def test_nothing_is_disabled_without_the_clean_home(tmp_path: Path) -> None:
    tv = FakeTv([STOCK], installed=False)
    with pytest.raises(Fail):
        stock_home.off(_adb(tv), tmp_path / "m", Log())
    assert not tv.disabled


def test_on_without_a_record(tmp_path: Path) -> None:
    """La preparó otro ordenador: si el inicio de serie es uno conocido y está deshabilitado, vuelve."""
    clean, known = f"{LAUNCHER}/.MainActivity", "com.google.android.tvlauncher/.MainActivity"
    stock_home.on(_adb(FakeTv([STOCK])), tmp_path / "m", Log())  # ya manda el de serie
    tv = FakeTv([known, clean])
    tv.disabled.add("com.google.android.tvlauncher")
    stock_home.on(_adb(tv), tmp_path / "m", Log())
    assert not tv.disabled
    with pytest.raises(Fail, match="No consta"):
        stock_home.on(_adb(FakeTv([clean])), tmp_path / "m", Log())


def test_the_clean_home_is_only_removed_with_the_stock_one_back() -> None:
    clean = f"{LAUNCHER}/.MainActivity"
    with pytest.raises(Fail, match="stock-home on"):
        device.remove(_adb(FakeTv([clean, STOCK])), [LAUNCHER], Log())
    tv = FakeTv([STOCK, clean])
    device.remove(_adb(tv), [LAUNCHER], Log())
    assert not tv.installed


def test_the_command_needs_a_current_tv(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TV_SERIAL", raising=False)
    assert cli.main(["stock-home", "off"]) == 2


def test_adb_goes_to_the_current_tv(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[list[str]] = []

    class Done:
        returncode = 0

    def fake(args: list[str], check: bool) -> Done:
        seen.append(args)
        return Done()

    monkeypatch.setenv("TVOPT_ADB", "adb")
    monkeypatch.setenv("TV_SERIAL", "tele:5555")
    monkeypatch.setattr(passthrough.subprocess, "run", fake)
    assert cli.main(["adb", "shell", "getprop", "--help"]) == 0
    cli.main(["adb", "pair", "tele:4000"])
    assert seen == [["adb", "-s", "tele:5555", "shell", "getprop", "--help"], ["adb", "pair", "tele:4000"]]
