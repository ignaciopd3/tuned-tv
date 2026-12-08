"""Pruebas de las funciones puras de las herramientas para jugar a los juegos del PC en la tele (tools/)."""

from __future__ import annotations

import base64
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pc_games_setup
import pc_monitors
import stream_fps
import sunshine_apps


def udp_table(*ports: int) -> bytes:
    rows = b"".join(bytes(4) + port.to_bytes(2, "big") + bytes(6) for port in ports)
    return len(ports).to_bytes(4, "little") + rows


def test_the_udp_table_gives_its_ports() -> None:
    assert pc_monitors.udp_ports(udp_table(53, 47998, 5353)) == {53, 47998, 5353}
    assert pc_monitors.udp_ports(udp_table()) == set()


def test_the_pad_button_only_turns_the_monitors_off_while_a_device_is_streaming() -> None:
    assert pc_monitors.decide("pad", any_on=True, streaming=False) is None  # con otra app en la tele, nada
    assert pc_monitors.decide("pad", any_on=True, streaming=True) == "off"
    assert pc_monitors.decide("pad", any_on=False, streaming=False) == "on"  # encender, siempre
    assert pc_monitors.decide("toggle", any_on=True, streaming=False) == "off"
    assert pc_monitors.decide("toggle", any_on=False, streaming=True) == "on"


def test_steam_games_come_from_every_library(tmp_path: Path) -> None:
    steam, other = tmp_path / "Steam", tmp_path / "Otra"
    for library in (steam, other):
        (library / "steamapps").mkdir(parents=True)
    first, second = (str(library).replace("\\", "\\\\") for library in (steam, other))  # Steam dobla las barras
    (steam / "steamapps" / "libraryfolders.vdf").write_text(
        f'"libraryfolders"\n{{\n\t"0"\n\t{{\n\t\t"path"\t\t"{first}"\n\t}}\n\t"1"\n\t{{\n\t\t"path"\t\t"{second}"\n\t}}\n}}\n',
        "utf-8",
    )
    for library, appid, name in ((steam, 753640, "Outer Wilds"), (steam, 228980, "Redist"), (other, 250900, "Isaac")):
        (library / "steamapps" / f"appmanifest_{appid}.acf").write_text(
            f'"AppState"\n{{\n\t"appid"\t\t"{appid}"\n\t"name"\t\t"{name}"\n}}\n', "utf-8"
        )
    assert sunshine_apps.steam_games(steam) == [
        {"name": "Outer Wilds", "steam": 753640},
        {"name": "Isaac", "steam": 250900},
    ]
    assert sunshine_apps.steam_games(tmp_path / "sin-steam") == []


def test_epic_games_skip_add_ons_and_half_installed_ones(tmp_path: Path) -> None:
    base = {"CatalogNamespace": "ns", "CatalogItemId": "item"}
    items = [
        {"DisplayName": "Juego", "AppName": "Game", **base},
        {"DisplayName": "Extra", "AppName": "Dlc", "MainGameAppName": "Game", **base},
        {"DisplayName": "A medias", "AppName": "Half", "bIsIncompleteInstall": True, **base},
    ]
    for i, item in enumerate(items):
        (tmp_path / f"{i}.item").write_text(json.dumps(item), "utf-8")
    assert sunshine_apps.epic_games(tmp_path) == [{"name": "Juego", "epic": ("ns", "item", "Game")}]


def test_the_epic_cover_is_the_tall_box(tmp_path: Path) -> None:
    catalog = tmp_path / "catcache.bin"
    images = [
        {"type": "DieselGameBox", "url": "https://x/wide"},
        {"type": "DieselGameBoxTall", "url": "https://x/tall"},
    ]
    catalog.write_bytes(base64.b64encode(json.dumps([{"id": "item", "keyImages": images}]).encode()))
    assert sunshine_apps.epic_cover(catalog, "item") == "https://x/tall"
    assert sunshine_apps.epic_cover(catalog, "otro") is None
    assert sunshine_apps.epic_cover(tmp_path / "no-existe", "item") is None


def test_each_kind_of_game_launches_its_own_way() -> None:
    assert sunshine_apps.entry({"name": "A", "steam": 7}) == {"name": "A", "detached": ["steam://rungameid/7"]}
    epic = sunshine_apps.entry({"name": "B", "epic": ("ns", "item", "App")})
    assert epic["cmd"] == "com.epicgames.launcher://apps/ns%3Aitem%3AApp?action=launch&silent=true"
    exe = Path("juegos") / "c" / "c.exe"
    # con ejecutable, «steam» solo sirve para la carátula
    loose = sunshine_apps.entry({"name": "C", "exe": str(exe), "steam": 9}, elevated=True)
    assert loose == {"name": "C", "cmd": f'"{exe}"', "working-dir": str(exe.parent), "elevated": True}
    assert "elevated" not in sunshine_apps.entry({"name": "C", "exe": str(exe)})
    assert sunshine_apps.slug("Overcooked! 2: Ñam") == "overcooked--2---am"


def test_frames_are_counted_by_the_gap_between_them() -> None:
    stamps = [0, 16_700_000, 33_400_000, 66_800_000, 150_000_000]  # ns: dos a tiempo, uno repetido, un hueco
    gaps = stream_fps.gaps_ms(stamps)
    assert [round(g, 1) for g in gaps] == [16.7, 16.7, 33.4, 83.2]
    assert stream_fps.classify(gaps) == (2, 1, 1)


def test_the_installer_is_picked_by_name_and_saved_by_project_and_version(tmp_path: Path) -> None:
    release = {"tag_name": "v12.2", "assets": [{"name": "app-root-release.apk"}, {"name": "app-nonRoot-release.apk"}]}
    repo, pattern, _hint = pc_games_setup.PROGRAMS["android"]
    asset = pc_games_setup.pick(release, pattern)
    assert asset is not None
    assert asset == {"name": "app-nonRoot-release.apk"}
    assert pc_games_setup.target(tmp_path, repo, release, asset) == tmp_path / "moonlight-android-v12.2.apk"
    assert pc_games_setup.pick({"assets": [{"name": "otro.zip"}]}, pattern) is None
    assert pc_games_setup.pick({}, pattern) is None


def test_a_download_is_only_good_with_the_published_fingerprint(tmp_path: Path) -> None:
    path = tmp_path / "x.apk"
    path.write_bytes(b"moonlight")
    good = "sha256:" + hashlib.sha256(b"moonlight").hexdigest()
    assert pc_games_setup.matches(path, good)
    assert not pc_games_setup.matches(path, "sha256:" + "0" * 64)
    assert not pc_games_setup.matches(path, good.removeprefix("sha256:"))
