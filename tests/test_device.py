"""La carpeta de cada aparato: dos teles del mismo modelo no comparten copias, y lo antiguo se copia sin tocarlo."""

from __future__ import annotations

from pathlib import Path

import pytest
from conftest import Engine, FakeTv

from tvopt import cli
from tvopt.core.device import Device, adopt_legacy, fingerprint
from tvopt.core.log import Fail, Log


@pytest.fixture(autouse=True)
def _home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TVOPT_HOME", str(tmp_path / "home"))


def _run(backups: Path, name: str, serial: str) -> None:
    before = backups / name / "before"
    before.mkdir(parents=True)
    (before / "props.txt").write_text(f"[ro.serialno]: [{serial}]\n", encoding="utf-8")


def _device(serial: str) -> Device:
    return Device("tcl", fingerprint({"ro.serialno": serial}))


def test_the_fingerprint_hides_the_serial_and_falls_back_to_the_address() -> None:
    got = fingerprint({"ro.serialno": "ABC123"})
    assert len(got) == 10 and "ABC123" not in got
    assert fingerprint({"ro.serialno": "unknown", "ro.boot.serialno": "ABC123"}) == got
    assert fingerprint({}, "tele-1") != fingerprint({}, "tele-2")
    assert fingerprint({}) == ""


def test_a_second_tv_of_the_same_model_never_rolls_back_the_first(engine: Engine, fake_tv: FakeTv) -> None:
    assert engine("--action", "debloat").returncode == 0
    props = fake_tv.tv / "props"
    props.write_text(props.read_text(encoding="utf-8").replace("SERIE-1", "SERIE-2"), encoding="utf-8", newline="\n")
    (fake_tv.tv / "files" / "tuned-tv.tgz").unlink()  # la otra tele no lleva la copia de la primera
    r = engine("--action", "rollback", "--all")
    assert r.returncode == 1 and "No hay runs pendientes" in r.stderr
    assert fake_tv.pkg_state("com.bloat.ads") == "disabled", "la segunda tele no recibe lo de la primera"


def test_legacy_backups_of_one_tv_are_copied_whole(tmp_path: Path) -> None:
    legacy = tmp_path / "backups"
    _run(legacy, "20260101-100000", "A")
    (legacy / "medidas").mkdir()
    (legacy / "medidas" / "m.json").write_text("{}", encoding="utf-8")
    (legacy / "ORIGINAL").write_text("20260101-100000\n", encoding="utf-8")
    adopt_legacy(_device("A"), legacy, Log())
    copied = _device("A").backups
    assert (copied / "20260101-100000" / "before" / "props.txt").is_file()
    assert (copied / "medidas" / "m.json").is_file() and (copied / "ORIGINAL").is_file()
    assert (legacy / "20260101-100000").is_dir(), "el original sigue en su sitio"


def test_mixed_legacy_backups_give_each_tv_its_own(tmp_path: Path) -> None:
    legacy = tmp_path / "backups"
    _run(legacy, "20260101-100000", "A")
    _run(legacy, "20260102-100000", "B")
    (legacy / "medidas").mkdir()
    (legacy / "ORIGINAL").write_text("20260101-100000\n", encoding="utf-8")
    adopt_legacy(_device("B"), legacy, Log())
    copied = _device("B").backups
    assert sorted(p.name for p in copied.iterdir()) == ["20260102-100000", "ORIGINAL"]
    assert (copied / "ORIGINAL").read_text(encoding="utf-8").strip() == "20260102-100000"
    adopt_legacy(_device("C"), legacy, Log())
    assert not _device("C").backups.exists()


def test_a_partial_copy_stops_instead_of_passing_for_good(tmp_path: Path) -> None:
    legacy = tmp_path / "backups"
    _run(legacy, "20260101-100000", "A")
    (_device("A").path / "backups.partial").mkdir(parents=True)
    with pytest.raises(Fail):
        adopt_legacy(_device("A"), legacy, Log())


def test_results_asks_which_tv_when_there_are_two(fake_tv: FakeTv, capsys: pytest.CaptureFixture[str]) -> None:
    for serial in ("A", "B"):
        Device("test", fingerprint({"ro.serialno": serial})).backups.mkdir(parents=True)
    assert cli.main(["resultados", "--perfil", "test"]) == 2
    assert "--device" in capsys.readouterr().err
