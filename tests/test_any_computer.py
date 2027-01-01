"""La misma tele desde dos ordenadores: uno deshace lo que hizo el otro, y se deja de fábrica aunque no haya copias."""

from __future__ import annotations

import io
import json
import tarfile
from pathlib import Path

import pytest
from conftest import Engine, FakeTv

from tvopt.core.device import Device, fingerprint
from tvopt.core.log import Log
from tvopt.features.launcher import source
from tvopt.platforms.android import memory
from tvopt.platforms.android.adb import Adb

STATE = "tuned-tv.tgz"


def _computer(monkeypatch: pytest.MonkeyPatch, fake_tv: FakeTv, name: str) -> Path:
    home = fake_tv.work / name
    monkeypatch.setenv("TVOPT_HOME", home.as_posix())
    return home


def _device(home: Path) -> Path:
    return next((home / "devices").glob("test-*"))


def _tar(path: Path, files: dict[str, bytes], mtime: int = 1) -> None:
    with tarfile.open(path, "w:gz") as tar:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size, info.mtime = len(data), mtime
            tar.addfile(info, io.BytesIO(data))


def test_another_computer_can_undo_everything(engine: Engine, fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch) -> None:
    first = _computer(monkeypatch, fake_tv, "uno")
    answered = Device("test", fingerprint({"ro.serialno": "SERIE-1"})).path
    answered.mkdir(parents=True)
    (answered / "answers.json").write_text("{}", encoding="utf-8")
    assert engine("--action", "debloat").returncode == 0
    assert engine("--action", "optimize").returncode == 0
    second = _computer(monkeypatch, fake_tv, "dos")
    done = engine("--action", "rollback", "--all")
    assert done.returncode == 0, done.stderr
    fake_tv.assert_original()
    original = "backups/ORIGINAL"
    assert (_device(first) / original).read_text() == (_device(second) / original).read_text()
    # Y el primero se entera de que ya está deshecho.
    _computer(monkeypatch, fake_tv, "uno")
    assert "No hay runs pendientes" in engine("--action", "rollback").stderr


def test_the_copy_is_on_the_tv_before_anything_changes(engine: Engine, fake_tv: FakeTv) -> None:
    (fake_tv.tv / "die_after").write_text("1", encoding="utf-8")
    engine("--action", "debloat")
    with tarfile.open(fake_tv.tv / "files" / STATE) as tar:
        assert any(name.endswith("/rollback.remote.sh") for name in tar.getnames())


def test_the_newest_choice_wins_and_travels(engine: Engine, fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch) -> None:
    home = _computer(monkeypatch, fake_tv, "uno")
    assert engine("--action", "debloat", "--dry-run").returncode == 0
    (_device(home) / "answers.json").write_text('{"keep": ["com.bloat.ads"]}', encoding="utf-8")
    assert engine("--action", "debloat").returncode == 0
    assert fake_tv.pkg_state("com.bloat.ads") == "enabled"
    home = _computer(monkeypatch, fake_tv, "dos")
    assert engine("--action", "debloat", "--dry-run").returncode == 0
    assert json.loads((_device(home) / "answers.json").read_text(encoding="utf-8")) == {"keep": ["com.bloat.ads"]}


def test_a_broken_copy_is_kept_and_does_not_stop_the_engine(engine: Engine, fake_tv: FakeTv) -> None:
    (fake_tv.tv / "files").mkdir()
    (fake_tv.tv / "files" / STATE).write_bytes(b"roto")
    done = engine("--action", "debloat")
    assert done.returncode == 0
    assert "No se pudo leer la copia" in done.stderr
    assert (fake_tv.tv / "files" / STATE).read_bytes() == b"roto"


def test_nothing_from_the_tv_leaves_its_folder(fake_tv: FakeTv, tmp_path: Path) -> None:
    (fake_tv.tv / "files").mkdir()
    bad = [
        "../fuera",
        "backups/../../fuera",
        "backups/medidas/..",
        "otro.txt",
        "backups/20260101-000000/../../../fuera",
    ]
    good = "backups/20260101-000000/plan.txt"
    _tar(fake_tv.tv / "files" / STATE, dict.fromkeys([*bad, good], b"x"))
    device = Device("test", "0123456789")
    assert memory.load(Adb("fake:5555"), device, Log())
    assert [p.relative_to(device.path).as_posix() for p in device.path.rglob("*") if p.is_file()] == [good]
    assert not list(tmp_path.rglob("fuera"))


def test_an_older_original_wins(fake_tv: FakeTv) -> None:
    (fake_tv.tv / "files").mkdir()
    _tar(fake_tv.tv / "files" / STATE, {"backups/ORIGINAL": b"20260101-000000\n"})
    device = Device("test", "0123456789")
    device.backups.mkdir(parents=True)
    (device.backups / "ORIGINAL").write_text("20260601-000000\n", encoding="utf-8")
    memory.load(Adb("fake:5555"), device, Log())
    assert (device.backups / "ORIGINAL").read_text(encoding="utf-8") == "20260101-000000\n"


def test_factory_without_copies(engine: Engine, fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch) -> None:
    _computer(monkeypatch, fake_tv, "uno")
    assert engine("--action", "all", "--include-caution").returncode == 0
    assert engine("--action", "factory").returncode == 1, "con copias, antes se deshacen"
    (fake_tv.tv / "files" / STATE).unlink()
    remap = fake_tv.setting("global", "CustomKey_4144")
    _computer(monkeypatch, fake_tv, "dos")
    before = (fake_tv.tv / "pkgs").read_bytes()
    plan = engine("--action", "factory", "--dry-run")
    assert plan.returncode == 0
    assert (fake_tv.tv / "pkgs").read_bytes() == before
    done = engine("--action", "factory")
    assert done.returncode == 0, done.stderr
    for pkg in ("com.bloat.ads", "com.bloat.bi", "com.user.app"):
        assert fake_tv.pkg_state(pkg) == "enabled"
    assert fake_tv.setting("global", "window_animation_scale") == ""
    assert fake_tv.setting("secure", "some_list") == ""
    assert fake_tv.appop("com.user.app", "RUN_ANY_IN_BACKGROUND") == "default"
    assert fake_tv.prop("persist.log.tag.Ruido") == ""
    assert fake_tv.setting("global", "CustomKey_4144") == remap, "los botones no se tocan"
    again = engine("--action", "factory")
    assert again.returncode == 0
    assert "Sin cambios" in again.stderr
    assert "No hay runs pendientes" in engine("--action", "rollback", "--all").stderr, "no se vuelve a limpiar sola"


def test_factory_leaves_what_someone_else_changed(engine: Engine, fake_tv: FakeTv) -> None:
    assert engine("--action", "factory").returncode == 0
    assert fake_tv.setting("global", "window_animation_scale") == "1.0"
    assert fake_tv.setting("secure", "some_list") == "a b'c"


def test_a_tv_set_up_before_gets_its_copy_without_changes(engine: Engine, fake_tv: FakeTv) -> None:
    assert engine("--action", "all").returncode == 0
    state = fake_tv.tv / "files" / STATE
    state.unlink()
    assert engine("--action", "all", "--dry-run").returncode == 0
    assert not state.exists(), "mirar no escribe en la tele"
    assert "Sin cambios" in engine("--action", "all").stderr
    assert state.is_file()


def test_gradle_and_tuned_tv_use_the_same_key(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for name in ("ANDROID_USER_HOME", "ANDROID_PREFS_ROOT"):
        monkeypatch.delenv(name, raising=False)
    (tmp_path / ".android").mkdir()
    (tmp_path / ".android" / "debug.keystore").write_bytes(b"clave")
    monkeypatch.setenv("ANDROID_SDK_HOME", str(tmp_path))
    assert source.signing_key() == b"clave"
