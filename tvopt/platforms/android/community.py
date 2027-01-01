"""Lo que ya se sabe de otras teles: las listas probadas de cleanyourtv, resumidas en lib/community.json.

Cada lista es una tele real de alguien: qué paquetes deshabilitó y cuáles dejó a propósito. Con eso, una tele sin
perfil no empieza de cero. El archivo va en el repositorio, así que no hace falta red. Para ponerlo al día, con un
clon de https://github.com/Gathin23/cleanyourtv:

    uv run python -m tvopt.platforms.android.community <clon>
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import cast

from tvopt.core.manifests import PKG_RE
from tvopt.core.profile import ROOT

PATH = ROOT / "lib" / "community.json"
URL = "https://github.com/Gathin23/cleanyourtv"
# Lo que una lista dice del mando, las entradas y la TV en directo de su placa. Lo demás de su inicio es gusto.
BOARD_KEYS = (
    "live_tv_package",
    "live_tv_input_id",
    "live_tv_action",
    "input_action",
    "input_uri_scheme",
    "handle_view_inputs",
    "source_panel_service",
    "source_panel_action",
    "settings_key_keycodes",
    "settings_key_panel",
    "stock_home_redirect",
    "app_keys",
)
# Qué se pierde, por el nombre del paquete y por lo que cuentan quienes lo quitaron. Gana la primera que acierta.
_COSTS = tuple(
    (cost, re.compile(words, re.I))
    for cost, words in (
        ("access", r"talkback|screen reader|accessibility|brailleback|switch access"),
        ("remote", r"\bremote'?s? (?:firmware|update|pairing)|pair(?:s|ing)? .{0,12}remote|dfuservice|rcupdater"),
        (
            "updates",
            r"\bota\b|firmware|system update|updater\b|upgrade|fota|(?-i:[a-z.]update|Update)",
        ),
        ("cast", r"chromecast|mediashell|\bcast\b|casting|airplay|miracast|mirror|dlna|dmr\b|screen ?shar|t-cast|wfd"),
        ("voice", r"assistant|alexa|katniss|\bvoice\b|dictation|microphone|text-to-speech|\btts\b"),
        ("home", r"launcherx|setupwraith|tvlauncher|tvrecommendations|leanbacklauncher|backdrop|dreamx|screensaver"),
        ("apps", r"\busb\b|media ?(?:player|cent)|gallery"),
    )
)
_VAGUE = re.compile(
    r"above|below|next|previous|same as|this unit|this owner|by choice|\(new\)|optional|see |here\b", re.I
)


@dataclass(frozen=True)
class Tv:
    """Una tele de otra persona, con su lista."""

    id: str
    name: str
    os: str
    off: frozenset[str]
    kept: frozenset[str]
    config: dict[str, object] = field(default_factory=lambda: {})


@dataclass(frozen=True)
class Community:
    tvs: tuple[Tv, ...]
    why: dict[str, str]
    costs: dict[str, str]


@cache
def load(path: Path = PATH) -> Community:
    data = cast("dict[str, list[list[object]]]", json.loads(path.read_text(encoding="utf-8")))
    rows = [cast("tuple[str, str, str]", row) for row in data["packages"]]
    names = [name for name, _cost, _why in rows]

    def some(indexes: object) -> frozenset[str]:
        return frozenset(names[i] for i in cast("list[int]", indexes))

    tvs = tuple(
        Tv(str(i), str(name), str(os), some(off), some(kept), cast("dict[str, object]", config))
        for i, name, os, off, kept, config in data["tvs"]
    )
    return Community(tvs, {n: why for n, _, why in rows if why}, {n: cost for n, cost, _ in rows if cost})


def read_list(text: str) -> tuple[dict[str, str], dict[str, str]]:
    """Una lista de cleanyourtv: (deshabilitados, los que deja comentados), cada uno con su motivo."""
    off: dict[str, str] = {}
    kept: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        into = kept if line.startswith("#") else off
        body, _, note = line.removeprefix("#").strip().partition("#")
        words = body.split()
        # Comentado, solo cuenta el nombre a solas: una frase que empieza por un paquete no es una línea de la lista.
        if words and PKG_RE.match(words[0]) and (into is off or len(words) == 1):
            into.setdefault(words[0], note.strip())
    return off, {name: note for name, note in kept.items() if name not in off}


def _cost(name: str, notes: Counter[str]) -> str:
    total = notes.total()
    for cost, words in _COSTS:
        if words.search(name) or (total and 2 * sum(n for note, n in notes.items() if words.search(note)) > total):
            return cost
    return ""


def _why(notes: Counter[str]) -> str:
    clear = [(n, note) for note, n in notes.items() if 3 < len(note) <= 90 and not _VAGUE.search(note)]
    return max(clear, key=lambda item: (item[0], -len(item[1])))[1] if clear else ""


def build(examples: Path, commit: str) -> str:
    """lib/community.json a partir de examples/: una línea por paquete y por tele, para leer bien los cambios."""
    notes: defaultdict[str, Counter[str]] = defaultdict(Counter)
    lists: list[tuple[str, dict[str, object], dict[str, str], dict[str, str], dict[str, object]]] = []
    for folder in sorted(p for p in examples.iterdir() if (p / "debloat.txt").is_file() and (p / "tv.json").is_file()):
        off, kept = read_list((folder / "debloat.txt").read_text(encoding="utf-8-sig", errors="replace"))
        for name, note in (*off.items(), *kept.items()):
            notes[name].update([note] if note else [])
        about = cast("dict[str, object]", json.loads((folder / "tv.json").read_text(encoding="utf-8-sig")))
        theme = folder / "config.json"
        config = cast("dict[str, object]", json.loads(theme.read_text(encoding="utf-8-sig")) if theme.is_file() else {})
        lists.append((folder.name, about, off, kept, {k: config[k] for k in BOARD_KEYS if k in config}))
    names = sorted({name for _, _, off, kept, _ in lists for name in (*off, *kept)})
    at = {name: i for i, name in enumerate(names)}

    def line(row: object) -> str:
        return json.dumps(row, ensure_ascii=False, separators=(",", ":"))

    packages = [line([n, _cost(n, notes[n]), _why(notes[n])]) for n in names]
    tvs = [
        line([i, about["tv"], about["os"], sorted(at[n] for n in off), sorted(at[n] for n in kept), config])
        for i, about, off, kept, config in lists
    ]
    head = f'"source":{line(URL)},"commit":{line(commit)},"license":"MIT, Copyright (c) 2026 Gathin"'
    return f'{{{head},\n"packages":[\n{",\n".join(packages)}\n],\n"tvs":[\n{",\n".join(tvs)}\n]}}\n'


if __name__ == "__main__":
    clone = Path(sys.argv[1])
    head = subprocess.run(["git", "-C", str(clone), "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
    PATH.write_text(build(clone / "examples", head.stdout.strip()), encoding="utf-8", newline="\n")
