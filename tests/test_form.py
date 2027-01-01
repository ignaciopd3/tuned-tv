"""El cuestionario: qué hay que preguntar según cómo está la tele, y nada se aplica hasta que alguien conteste."""

from __future__ import annotations

import json
from typing import Any

import pytest
from conftest import Engine, FakeTv

from tvopt import cli
from tvopt.core import current
from tvopt.core.device import Device, fingerprint

DEVICE = Device("test", fingerprint({"ro.serialno": "SERIE-1"}))


@pytest.fixture
def new_tv(fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch) -> FakeTv:
    """Una tele que nadie ha preparado: con voz, un reproductor de fábrica, la ubicación puesta y una consola."""
    (DEVICE.path / "answers.json").unlink()
    current.save("fake:5555", "test", DEVICE.id)
    _add(fake_tv, "pkgs", "com.maker.voice enabled s", "com.maker.player enabled s")
    _add(fake_tv, "props", "[ro.build.version.release]: [14]")
    _add(fake_tv, "settings.secure", "location_mode=3")
    _add(fake_tv, "leanback", "com.maker.player/.Main", "com.user.app/.Main")
    _add(
        fake_tv,
        "hdmi",
        "  CEC: logical_address: 0x00 device_type: 0 display_name: TV power_status: 0 port_id: 0",
        "  CEC: logical_address: 0x04 device_type: 4 display_name: Mi consola power_status: 0 port_id: 2",
    )
    with (fake_tv.profile / "packages.caution").open("a", encoding="utf-8", newline="\n") as f:
        f.write("com.maker.voice voice   # asistente\ncom.maker.player apps   # reproductor\n")
    (fake_tv.profile / "launcher").mkdir()
    theme = {"live_tv_package": "com.tcl.tv", "dock_apps": []}
    (fake_tv.profile / "launcher" / "config.json").write_text(json.dumps(theme), encoding="utf-8")
    monkeypatch.delenv("TV_SERIAL")
    return fake_tv


def _add(tv: FakeTv, name: str, *lines: str) -> None:
    with (tv.tv / name).open("a", encoding="utf-8", newline="\n") as f:
        f.writelines(f"{line}\n" for line in lines)


def _change(tv: FakeTv, name: str, old: str, new: str) -> None:
    text = (tv.tv / name).read_text(encoding="utf-8")
    assert old in text
    (tv.tv / name).write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def _run(capsys: pytest.CaptureFixture[str], *args: str) -> dict[str, Any]:
    assert cli.main([*args]) == 0
    return json.loads(capsys.readouterr().out.splitlines()[-1])


ALL = ("--level", "moderate", "--clean-home", "no", "--dns", "no", "--apps", "--privacy", "location")


def test_the_form_asks_what_this_tv_needs(new_tv: FakeTv, capsys: pytest.CaptureFixture[str]) -> None:
    before = {p.name: p.read_bytes() for p in new_tv.tv.iterdir() if p.is_file()}
    said = _run(capsys, "form", "--json")
    assert {p.name: p.read_bytes() for p in new_tv.tv.iterdir() if p.is_file()} == before, "solo lee"
    ask = said["ask"]
    assert ask["level"] == {"safe": 2, "moderate": 4, "aggressive": 5, "recommended": "moderate"}
    assert ask["keep"] == {"voice": ["com.maker.voice"]}, "solo lo que esta tele tiene"
    assert ask["clean_home"] == {"now": False}
    assert ask["dns"] == {"now": "off", "recommended": "p2.freedns.controld.com"}
    assert ask["dock"] == {
        "apps": ["com.maker.player", "com.user.app"],
        "go_if_left_out": ["com.maker.player", "com.user.app"],
    }
    assert ask["privacy"] == {"microphone": "switch", "location": "on", "ads": "?", "usage": "?"}
    assert said["hdmi"] == ["Mi consola"] and said["chosen"] == {}


def test_what_is_already_done_is_not_asked(new_tv: FakeTv, capsys: pytest.CaptureFixture[str]) -> None:
    pkgs = (
        (new_tv.tv / "pkgs").read_text(encoding="utf-8").replace("com.maker.voice enabled", "com.maker.voice disabled")
    )
    (new_tv.tv / "pkgs").write_text(pkgs, encoding="utf-8", newline="\n")
    secure = (new_tv.tv / "settings.secure").read_text(encoding="utf-8").replace("location_mode=3", "location_mode=0")
    (new_tv.tv / "settings.secure").write_text(secure, encoding="utf-8", newline="\n")
    _add(new_tv, "settings.global", "private_dns_mode=hostname", "private_dns_specifier=dns.de.la.casa")
    (new_tv.tv / "hdmi").unlink()
    said = _run(capsys, "form", "--json")
    assert "keep" not in said["ask"] and "location" not in said["ask"]["privacy"] and said["hdmi"] == []
    assert said["ask"]["dns"] == {"now": "dns.de.la.casa", "recommended": "dns.de.la.casa"}, (
        "el que puso la casa, se queda"
    )


def test_an_old_tv_has_no_microphone_switch(new_tv: FakeTv, capsys: pytest.CaptureFixture[str]) -> None:
    _change(new_tv, "props", "release]: [14]", "release]: [11]")
    assert _run(capsys, "form", "--json")["ask"]["privacy"]["microphone"] == "only_without_voice"


def test_nothing_is_applied_until_someone_answers(
    engine: Engine, new_tv: FakeTv, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TV_SERIAL", "fake:5555")
    r = engine("--action", "all")
    assert r.returncode == 2 and "run.py form" in r.stderr
    assert new_tv.pkg_state("com.bloat.ads") == "enabled"
    assert engine("--action", "all", "--dry-run").returncode == 0, "mirar el plan no cambia nada"
    assert cli.main(["launcher", "--profile", "test"]) == 2, "el inicio limpio tampoco entra sin preguntar"
    assert "run.py form" in capsys.readouterr().err

    assert cli.main(["choose", *ALL]) == 2, "primero, mirar qué hay que decidir en esta tele"
    assert cli.main(["form"]) == 0
    capsys.readouterr()
    assert cli.main(["choose", "--level", "aggressive", "--clean-home", "yes"]) == 2
    err = capsys.readouterr().err
    assert all(f"--{name}" in err for name in ("dns", "dock", "privacy", "apps", "keep")), err
    assert not (DEVICE.path / "answers.json").exists(), "a medias no se guarda nada"

    assert _run(capsys, "choose", *ALL)["privacy"] == ["location"]
    assert engine("--action", "all").returncode == 0
    assert new_tv.pkg_state("com.bloat.ads") == "disabled"
    assert new_tv.pkg_state("com.maker.voice") == "enabled"
    later = _run(capsys, "choose", "--level", "safe")
    assert later["level"] == "safe" and later["apps"] == [], "después, lo que no se nombra no cambia"


def test_by_hand_the_level_is_the_answer(engine: Engine, new_tv: FakeTv, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TV_SERIAL", "fake:5555")
    assert engine("--action", "debloat", "--level", "safe").returncode == 0
    assert new_tv.pkg_state("com.bloat.ads") == "disabled"
