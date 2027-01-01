"""Las respuestas de cada casa: niveles, lo que se conserva y lo que cambia, sin editar el perfil."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from conftest import Engine, FakeTv

from tvopt import cli
from tvopt.core import answers, current
from tvopt.core.answers import Answers
from tvopt.core.device import Device, fingerprint
from tvopt.core.profile import ProfileError
from tvopt.features.launcher import theme
from tvopt.platforms.android import engine as motor

HOME = motor.HOME_PKG


def _wants() -> motor.Wants:
    return motor.Wants(
        pkgs=dict.fromkeys(("ads", "reader", "manual", "music", "voice1", "wizard"), "disable"),
        costs={"reader": "access", "music": "apps", "voice1": "voice", "wizard": "home"},
        optional={"manual", "music", "voice1", "wizard"},
        sets={
            "global private_dns_mode": "hostname",
            "secure enabled_accessibility_services": f"{HOME}/.Keys",
            "secure accessibility_enabled": "1",
            "global window_animation_scale": "0.5",
        },
        set_order=[
            "global private_dns_mode",
            "secure enabled_accessibility_services",
            "secure accessibility_enabled",
            "global window_animation_scale",
        ],
        with_settings=True,
    )


def _pkgs(chosen: Answers, caution: bool = False, level: str = "") -> set[str]:
    return set(motor.select(_wants(), caution, chosen, level).pkgs)


def test_without_answers_everything_is_as_before() -> None:
    assert _pkgs(Answers()) == {"ads", "reader"}
    assert _pkgs(Answers(), caution=True) == set(_wants().pkgs)


@pytest.mark.parametrize(
    ("level", "expected"),
    [
        ("safe", {"ads", "wizard"}),
        ("moderate", {"ads", "wizard", "manual", "music"}),
        ("aggressive", {"ads", "wizard", "manual", "music", "voice1", "reader"}),
    ],
)
def test_levels(level: str, expected: set[str]) -> None:
    assert _pkgs(Answers(level=level, clean_home=True)) == expected
    assert _pkgs(Answers(clean_home=True), level=level) == expected, "--level manda igual que lo guardado"


def test_the_stock_home_keeps_its_parts() -> None:
    chosen = Answers(level="aggressive", clean_home=False)
    got = motor.select(_wants(), False, chosen)
    assert "wizard" not in got.pkgs
    assert got.set_order == ["global private_dns_mode", "global window_animation_scale"]
    assert "wizard" not in _pkgs(Answers(level="safe")), "sin contestar, no se toca el inicio de serie"


def test_what_the_house_uses_stays() -> None:
    assert "voice1" not in _pkgs(Answers(level="aggressive", keep=("voice",)))
    assert "manual" not in _pkgs(Answers(level="aggressive", keep=("manual",)))
    assert "music" not in _pkgs(Answers(level="aggressive", launcher={"dock_apps": ["music"]}))


def test_dns() -> None:
    assert "global private_dns_mode" not in motor.select(_wants(), False, Answers(dns=False)).sets
    got = motor.select(_wants(), False, Answers(dns="dns.example.org"))
    assert got.sets["global private_dns_specifier"] == "dns.example.org"
    assert "global private_dns_specifier" in got.set_order
    only_packages = motor.Wants(pkgs={"ads": "disable"})
    assert not motor.select(only_packages, False, Answers(dns="dns.example.org")).sets


@pytest.mark.parametrize(
    "bad",
    [
        [],
        {"level": "extreme"},
        {"dns": "no es un host"},
        {"dns": "x'; reboot"},
        {"keep": ["$(reboot)"]},
        {"launcher": {"dock_apps": "com.a"}},
        {"otro": 1},
    ],
)
def test_bad_answers_are_refused(bad: object) -> None:
    with pytest.raises(ProfileError):
        answers.parse(bad)


def test_choose_adds_up_and_the_engine_obeys(
    engine: Engine, fake_tv: FakeTv, capsys: pytest.CaptureFixture[str]
) -> None:
    device = Device("test", fingerprint({"ro.serialno": "SERIE-1"}))
    assert cli.main(["choose", "--level", "safe"]) == 2, "sin tele actual"
    current.save("fake:5555", "test", device.id)
    assert cli.main(["choose", "--level", "moderate", "--clean-home", "no"]) == 0
    capsys.readouterr()
    assert cli.main(["choose", "--keep", "com.bloat.ads"]) == 0
    assert json.loads(capsys.readouterr().out) == {
        "level": "moderate",
        "clean_home": False,
        "keep": ["com.bloat.ads"],
    }
    r = engine("--action", "debloat", "--json")
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["kinds"] == {"pkg": 2} and got["dry_run"] is False and Path(got["plan"]).is_file()
    assert len(r.stdout.splitlines()) == 1 and "[INFO]" not in r.stderr
    assert fake_tv.pkg_state("com.bloat.ads") == "enabled"
    assert cli.main(["choose", "--dns", "nada bueno"]) == 2
    assert device.answers.level == "moderate", "una respuesta mala no pisa las buenas"


def test_check_json(engine: Engine, fake_tv: FakeTv, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["check", "--profile", "test", "--json"]) == 1
    before = json.loads(capsys.readouterr().out)
    assert before["ok"] is False and any("com.bloat.ads" in x for x in before["missing"])
    assert engine("--action", "all").returncode == 0
    assert cli.main(["check", "--profile", "test", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["missing"] == []


def test_the_launcher_config_of_the_house(tmp_path: Path) -> None:
    (tmp_path / "config.json").write_text('{"dock_apps": ["com.a"], "columns": 7}', encoding="utf-8")
    out = tmp_path / "casa" / "config.json"
    assert theme.household(tmp_path, {}, out) == tmp_path / "config.json" and not out.exists()
    merged = theme.household(tmp_path, {"dock_apps": ["com.b"]}, out)
    assert json.loads(merged.read_text(encoding="utf-8")) == {"dock_apps": ["com.b"], "columns": 7}


def test_what_was_removed_has_no_tile_if_the_firmware_brings_it_back(tmp_path: Path) -> None:
    # com.tcl.ttvs reactivó T-Exhibition al actualizarla y su ficha salió en el inicio.
    (tmp_path / "config.json").write_text('{"hidden_apps": ["com.a"]}', encoding="utf-8")
    out = tmp_path / "casa" / "config.json"
    merged = theme.household(tmp_path, {"hidden_apps": ["com.b"]}, out, ["com.c", "com.b"])
    assert json.loads(merged.read_text(encoding="utf-8")) == {"hidden_apps": ["com.b", "com.c"]}
