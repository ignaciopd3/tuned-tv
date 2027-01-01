"""run.py draft: una tele sin perfil sale de los casos anteriores, y lo que nadie conoce no se toca."""

from __future__ import annotations

import json
import shutil
from dataclasses import replace
from pathlib import Path

import pytest
from conftest import FakeTv

from tvopt import cli
from tvopt.core import current
from tvopt.core.manifests import load_protected
from tvopt.platforms.android import community, draft, engine

ROOT = Path(__file__).resolve().parent.parent
PROTECTED = load_protected(ROOT / "lib" / "protected.list")
LAUNCHERX = draft.LAUNCHERX
KEYBOARD = "com.tcl.inputmethod.international"

# Una TCL con la placa G08 de otra región: no es la del perfil, pero sí la misma placa.
TCL = {
    "props": {
        "ro.product.manufacturer": "TCL",
        "ro.product.model": "Smart TV Pro",
        "ro.product.name": "G08_4K_GB",
        "ro.product.device": "G08",
        "ro.board.platform": "mt5896",
        "ro.build.version.release": "14",
        "ro.product.cpu.abilist": "armeabi-v7a",
        "ro.boot.client_type": "TCL-XX-MT9999-S1",
        "ro.serialno": "SERIE-1",
    },
    "system": [
        "com.android.systemui",
        "com.google.android.ext.services",
        "com.google.android.feedback",
        "com.google.android.katniss",
        "com.netflix.ninja",
        "com.tcl.esticker",
        "com.tcl.interactive",
        "com.tcl.nadie.lo.conoce",
        "com.tcl.tv",
        KEYBOARD,
        LAUNCHERX,
        draft.SETUP_WIZARD,
    ],
}


def _is(fake_tv: FakeTv, tv: dict[str, object], monkeypatch: pytest.MonkeyPatch) -> Path:
    """Convierte la tele simulada en otra, con los perfiles de verdad al lado."""
    props, system = tv["props"], tv["system"]
    assert isinstance(props, dict) and isinstance(system, list)
    lines = "".join(f"[{k}]: [{v}]\n" for k, v in props.items())
    (fake_tv.tv / "props").write_text(lines, encoding="utf-8", newline="\n")
    pkgs = "".join(f"{p} enabled s\n" for p in system) + "com.de.la.casa enabled 3\n"
    (fake_tv.tv / "pkgs").write_text(pkgs, encoding="utf-8", newline="\n")
    (fake_tv.tv / "settings.secure").write_text(f"default_input_method={KEYBOARD}/.Ime\n", encoding="utf-8")
    (fake_tv.tv / "leanback").write_text("com.netflix.ninja/.Main\ncom.tcl.tv/.Main\n", encoding="utf-8")
    (fake_tv.tv / "homes").write_text(f"{LAUNCHERX}/.Home\n{draft.SETUP_WIZARD}/.Recovery\n", encoding="utf-8")
    root = fake_tv.work / "reales"
    shutil.copytree(ROOT / "profiles", root)
    monkeypatch.setenv("TV_OPT_PROFILES_DIR", root.as_posix())
    return root


def _run(capsys: pytest.CaptureFixture[str], *args: str) -> dict[str, object]:
    assert cli.main([*args, "--json"]) == 0
    return json.loads(capsys.readouterr().out.splitlines()[-1])


def test_a_new_model_starts_from_its_board(
    fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = _is(fake_tv, TCL, monkeypatch)
    before = {p.name: p.read_bytes() for p in fake_tv.tv.iterdir() if p.is_file()}
    seen = _run(capsys, "detect")
    assert seen["profile"] is None
    assert seen["similar"][0] == "tcl-g08-mt9653", "la misma placa antes que la misma marca"  # type: ignore[index]

    said = _run(capsys, "draft")
    assert said["case"] == "board" and said["profile"] == "tcl-g08-mt5896"
    assert said["based_on"][:1] == ["tcl-g08-mt9653"], "primero, el perfil de la misma placa"  # type: ignore[index]
    assert {p.name: p.read_bytes() for p in fake_tv.tv.iterdir() if p.is_file()} == before, "en la tele, nada"
    assert current.profile() == said["profile"], "las demás órdenes ya la conocen"

    own = draft.says(root / "tcl-g08-mt5896")
    assert own["com.tcl.esticker"].where == "remove"
    assert own["com.google.android.katniss"].cost == "voice"
    assert own["com.tcl.interactive"].where == "keep", "lo que el perfil de la placa conserva, se conserva"
    for untouched in ("com.tcl.tv", KEYBOARD, LAUNCHERX, "com.google.android.ext.services", "com.android.systemui"):
        assert untouched not in own
    text = "".join(p.read_text(encoding="utf-8") for p in (root / "tcl-g08-mt5896").rglob("*") if p.is_file())
    assert "# com.tcl.nadie.lo.conoce" in text, "queda apuntado"
    assert "com.de.la.casa" not in text, "lo que instaló la casa no entra en un perfil, que es público"

    assert _run(capsys, "detect")["profile"] == said["profile"]
    assert engine.main(["--profile", str(said["profile"]), "--action", "all", "--dry-run", "--json"]) == 0
    assert json.loads(capsys.readouterr().out.splitlines()[-1])["kinds"]["pkg"] >= 2


def test_another_computer_drafts_the_same_and_knows_the_tv(
    fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = _is(fake_tv, TCL, monkeypatch)
    first = _run(capsys, "draft")
    assert first["seen_before"] is False
    asked = _run(capsys, "form")["ask"]
    assert isinstance(asked, dict) and {"level", "keep", "dock", "privacy"} <= set(asked), "también sin perfil anterior"
    answers = ("--level", "moderate", "--clean-home", "yes", "--dns", "yes", "--dock", "--apps", "--privacy")
    assert cli.main(["choose", *answers]) == 0
    assert engine.main(["--profile", str(first["profile"]), "--action", "debloat", "--json"]) == 0
    assert fake_tv.pkg_state("com.tcl.esticker") == "disabled"
    capsys.readouterr()
    own = root / str(first["profile"])
    lists = (own / "packages.remove").read_bytes()
    shutil.rmtree(own)
    monkeypatch.setenv("TVOPT_HOME", (fake_tv.work / "otro-ordenador").as_posix())
    again = _run(capsys, "draft", "--serial", "fake:5555")
    assert again["profile"] == first["profile"] and again["seen_before"] is True
    assert (own / "packages.remove").read_bytes() == lists
    assert engine.main(["--profile", str(first["profile"]), "--action", "rollback", "--all"]) == 0
    assert fake_tv.pkg_state("com.tcl.esticker") == "enabled", "se deshace desde cualquier ordenador"


def test_a_tv_with_a_profile_keeps_it(
    fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    same = {**TCL, "props": {**TCL["props"], "ro.boot.client_type": "TCL-EU-MT9653-S1"}}  # type: ignore[dict-item]
    root = _is(fake_tv, same, monkeypatch)
    folders = sorted(p.name for p in root.iterdir())
    said = _run(capsys, "draft")
    assert said["profile"] == "tcl-g08-mt9653" and said["case"] == "profile"
    assert sorted(p.name for p in root.iterdir()) == folders


def test_an_unknown_brand_uses_what_all_tvs_share(
    fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    props = {"ro.product.manufacturer": "Nadie", "ro.product.model": "Tele X1", "ro.product.device": "nadie_x1"}
    root = _is(fake_tv, {**TCL, "props": props}, monkeypatch)
    said = _run(capsys, "draft")
    assert said["case"] == "generic" and said["profile"] == "nadie-tele-x1"
    own = draft.says(root / "nadie-tele-x1")
    assert own["com.google.android.feedback"].where == "remove"
    assert own[draft.SETUP_WIZARD].cost == "home"
    config = json.loads((root / "nadie-tele-x1" / "launcher" / "config.json").read_text(encoding="utf-8"))
    assert "app_keys" not in config and "live_tv_input_id" not in config, "los botones de otra marca no valen aquí"
    assert config["dock_apps"] == ["com.tcl.tv", "com.netflix.ninja"]


@pytest.mark.parametrize(
    ("tuner", "kept"),
    [("com.tcl.tvinput/.TunerInputService/HW2", True), ("com.tcl.tvinput/.TDTVInputService/HW1413742848", False)],
)
def test_the_live_tv_tile_only_points_at_a_tuner_this_tv_has(
    fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tuner: str, kept: bool
) -> None:
    # La misma placa con otro chip puede numerar la antena de otra forma: la casilla de la TDT no abriría nada.
    root = _is(fake_tv, TCL, monkeypatch)
    (fake_tv.tv / "inputs").write_text(f"  TvInputInfo{{id={tuner}, pkg=com.tcl.tvinput}}\n", encoding="utf-8")
    said = _run(capsys, "draft")
    config = json.loads((root / str(said["profile"]) / "launcher" / "config.json").read_text(encoding="utf-8"))
    assert config["live_tv_package"] == "com.tcl.tv" and config["dock_apps"][0] == "com.tcl.tv"
    assert ("live_tv_input_id" in config, "launch_actions" in config) == (kept, kept)


def test_a_newer_board_brings_its_remote_buttons(
    fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Una TCL más nueva que cualquier perfil (G17, la de la C8L): sin el inicio de Google, sus botones no abren nada.
    props = {**TCL["props"], "ro.product.name": "G17_4K_GB", "ro.product.device": "G17", "ro.board.platform": "mt9655"}  # type: ignore[dict-item]
    root = _is(fake_tv, {**TCL, "props": props}, monkeypatch)
    said = _run(capsys, "draft")
    assert said["based_on"][0] == "tcl-65c8l-google-tv"  # type: ignore[index]
    config = json.loads((root / str(said["profile"]) / "launcher" / "config.json").read_text(encoding="utf-8"))
    assert {"4062:com.netflix.ninja", "83:settings", "4001:com.tcl.tv"} <= set(config["app_keys"])
    assert not [k for k in config["app_keys"] if "youtube" in k], "solo las apps que tiene esta tele"
    assert "live_tv_input_id" not in config, "la entrada de la TDT es de cada placa"


def _facts(profile: draft.Known, brand: str) -> draft.Facts:
    live = profile.config.get("live_tv_package")
    info = {"brand": brand, "model": "", "name": "", "device": "", "chip": ""}
    return draft.Facts(info, frozenset(profile.says) | ({str(live)} if live else set()), frozenset(), "")


PROFILES = draft.known(ROOT / "profiles")


@pytest.mark.parametrize("profile", PROFILES, ids=[p.id for p in PROFILES])
def test_hiding_a_profile_its_tv_is_still_understood(profile: draft.Known) -> None:
    """Cada perfil probado en una tele de verdad, escondido: con los demás y la comunidad sale casi lo mismo."""
    others = [p for p in PROFILES if p.id != profile.id]
    got = draft.make(_facts(profile, profile.id.split("-")[0].replace("fire", "amazon")), others, PROTECTED)
    gone = [p for p, v in profile.says.items() if v.where != "keep"]
    found = [p for p in gone if p in got.verdicts and got.verdicts[p].where != "keep"]
    assert len(found) >= 0.8 * len(gone), sorted(set(gone) - set(found))
    assert not PROTECTED & set(got.verdicts)


def test_what_a_lone_list_removes_without_a_reason_stays() -> None:
    lone = next(
        (tv, pkg)
        for tv in community.load().tvs
        for pkg in sorted(tv.off)
        if pkg not in community.load().why and sum(pkg in other.off for other in community.load().tvs) == 1
    )
    tv, pkg = lone
    facts = replace(_facts(PROFILES[-1], "Nadie"), installed=frozenset({pkg, LAUNCHERX}))
    assert pkg not in draft.make(facts, PROFILES, PROTECTED).verdicts, f"{pkg} solo lo quita {tv.id}"


@pytest.mark.parametrize(
    "pkg",
    [
        "android.ext.shared",
        "com.android.providers.media.module",
        "com.google.android.inputmethod.latin",
        "com.marca.tvinput",
        "com.mediatek.tv.service",
        "com.marca.hdmi.control",
    ],
)
def test_the_core_never_enters_a_draft(pkg: str) -> None:
    facts = replace(_facts(PROFILES[-1], "TCL"), installed=frozenset({pkg, LAUNCHERX}))
    got = draft.make(facts, PROFILES, PROTECTED)
    assert pkg not in got.verdicts and pkg not in got.unknown


def test_the_community_file_is_up_to_date_with_its_reader(tmp_path: Path) -> None:
    tv = tmp_path / "marca-x1"
    tv.mkdir()
    (tv / "debloat.txt").write_text(
        "# Una tele\ncom.ads  # shows ads\n# com.cast.app  # Chromecast\n", encoding="utf-8"
    )
    (tv / "tv.json").write_text('{"tv": "Marca X1", "os": "Google TV 14", "brand": "Marca"}', encoding="utf-8")
    (tv / "config.json").write_text('{"live_tv_package": "com.live", "columns": 5}', encoding="utf-8")
    out = tmp_path / "community.json"
    out.write_text(community.build(tmp_path, "abc"), encoding="utf-8")
    got = community.load(out)
    assert got.tvs == (
        community.Tv(
            "marca-x1",
            "Marca X1",
            "Google TV 14",
            frozenset({"com.ads"}),
            frozenset({"com.cast.app"}),
            {"live_tv_package": "com.live"},
        ),
    )
    assert got.costs == {"com.cast.app": "cast"} and got.why["com.ads"] == "shows ads"
    assert len(community.load().tvs) > 400
