"""Escribe en profiles/ el perfil que ha decidido draft.py: las listas, los ajustes, el inicio limpio y su README."""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import cast

from tvopt.core.i18n import tr
from tvopt.core.log import Fail
from tvopt.core.manifests import COSTS, load_protected
from tvopt.core.profile import ROOT
from tvopt.features.launcher.device import LAUNCHER
from tvopt.platforms.android import community
from tvopt.platforms.android.adb import Adb
from tvopt.platforms.android.draft import (
    OWN_BOARD,
    Draft,
    Facts,
    appops,
    known,
    live_apps,
    make,
    match_of,
    profile_id,
    read,
)

# Permisos de nuestras propias apps, que aún no están instaladas al escribir el perfil.
_OURS = (LAUNCHER, "io.github.sumyabazar1.weather", "io.github.ignaciopd3.casa")


def _line(draft: Draft, pkg: str) -> str:
    v = draft.verdicts[pkg]
    words = [pkg, *(["uninstall"] if v.method == "uninstall" else []), *([v.cost] if v.cost else [])]
    return f"{'   '.join(words)}   # {v.why or 'lo quita el perfil más cercano'}"


def _packages(draft: Draft) -> tuple[str, str]:
    """packages.remove y packages.caution."""
    of = {where: [p for p, v in draft.verdicts.items() if v.where == where] for where in ("remove", "caution", "keep")}
    remove = [
        "# Anuncios, rastreo, demos y lo que nadie echa en falta. Formato: paquete [disable|uninstall]   # motivo",
        f"# Borrador de run.py draft a partir de: {', '.join(draft.based_on) or 'lo común a las teles conocidas'}.",
        "",
        *(_line(draft, p) for p in of["remove"]),
    ]
    if draft.base.fire:
        remove.insert(
            2, "# Sale del catálogo de dumbtv (https://github.com/humblemuzzu/dumbtv): CC BY-SA 4.0, como él."
        )
    caution = [
        "# Lo que alguien puede echar en falta, por lo que se pierde.",
        "# Formato: paquete [disable|uninstall] [coste]   # motivo",
    ]
    for cost in ("", *COSTS):
        lines = [_line(draft, p) for p in of["caution"] if draft.verdicts[p].cost == cost]
        caution += ["", *lines] if lines else []
    caution += ["", "# Se quedan, aunque parezcan sobrar:"]
    caution += [f"# KEEP {p}   # {draft.verdicts[p].why}" for p in of["keep"]]
    caution += ["", "# Del fabricante y sin pruebas bastantes: no se tocan. Al averiguar qué son, súbelos a su sitio."]
    caution += [f"# {p}{f'   # {why}' if why else ''}" for p, why in draft.unknown.items()]
    return "\n".join(remove) + "\n", "\n".join(caution) + "\n"


def theme(draft: Draft, facts: Facts, live: frozenset[str]) -> dict[str, object]:
    """El inicio limpio: el del perfil más parecido, con la TV en directo, las entradas y las apps de esta tele."""
    config = dict(draft.base.config)
    if not draft.same_board:
        for key in OWN_BOARD:
            if key != "stock_home_redirect":  # va con el inicio de serie, y la base se elige con el mismo
                config.pop(key, None)
        for tv in community.load().tvs:
            if tv.id in draft.based_on:
                config |= {k: v for k, v in tv.config.items() if k not in ("app_keys", "live_tv_input_id")}
        if draft.buttons:
            config["app_keys"] = list(draft.buttons)
    elif facts.inputs and config.get("live_tv_input_id") not in facts.inputs:
        config.pop("live_tv_input_id", None)  # esta tele numera sus entradas de otra forma: que las busque el inicio
        config.pop("launch_actions", None)
    channel = next((pkg for pkg in sorted(live) if pkg in facts.installed), "")
    if channel and config.get("live_tv_package") != channel:
        config |= {"live_tv_package": channel}
    if channel and not draft.same_board:
        config |= {"app_labels": [f"{channel}=TDT"], "app_banners": [f"{channel}=banner_tdt_glass"]}
    dock = cast("list[str]", config.get("dock_apps", []))
    config["dock_apps"] = list(dict.fromkeys([*([channel] if channel else []), *(a for a in dock if a in facts.apps)]))
    return config


def _lines(draft: Draft, name: str) -> list[str]:
    """Las líneas de un archivo del perfil base, con sus motivos y sin los comentarios que hablan de la otra tele."""
    path = draft.base.folder / name
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    return [line for line in lines if line.strip() and not line.startswith("#")]


def files(draft: Draft, facts: Facts, live: frozenset[str]) -> dict[str, str]:
    """El perfil entero: nombre del archivo → contenido."""
    info, base = facts.info, draft.base.id
    prop, value = match_of(facts)
    title = " · ".join(p for p in (f"{info['brand']} {info['model']}", info["device"], info["chip"]) if p)
    remove, caution = _packages(draft)
    removed = {p for p, v in draft.verdicts.items() if v.where == "remove"}
    ops = [
        line
        for pkg, op, line in appops(draft.base.folder)
        if op not in facts.bad_ops and (pkg in _OURS or (pkg in facts.installed and pkg not in removed))
    ]
    remap = [line for line in _lines(draft, "remap.conf") if draft.same_board or "CustomKey_" not in line]
    props = _lines(draft, "props.conf") if draft.same_board else []

    def conf(what: str, lines: Iterable[str]) -> str:
        return f"# {what}. Punto de partida: {base}.\n" + "".join(f"{line}\n" for line in lines)

    env = (
        f'PROFILE_NAME="{title}"',
        f"MATCH_PROP={prop}",
        f'MATCH_VALUE="{value}"',
        f"ABI={info['abi'].split(',')[-1]}",
    )
    return {
        "profile.env": "\n".join(env) + "\n",
        "packages.remove": remove,
        "packages.caution": caution,
        "settings.conf": conf("Ajustes del sistema: namespace clave valor   # motivo", _lines(draft, "settings.conf")),
        "remap.conf": conf("Teclas del mando (run.py engine --action remap)", remap),
        "appops.conf": conf("Permisos por app: paquete OPERACIÓN modo   # motivo", ops),
        "props.conf": conf("Nivel del registro por etiqueta: propiedad nivel   # motivo", props),
        "launcher/config.json": json.dumps(theme(draft, facts, live), ensure_ascii=False, indent=2) + "\n",
        "README.md": _readme(_ENGLISH, draft, facts, title),
        "README.es.md": _readme(_SPANISH, draft, facts, title),
    }


_ENGLISH = """# {title}

**[Español](README.es.md)**

Draft written by `run.py draft`, **not tested on a TV yet**. Closest earlier cases: {source}.

| | |
|---|---|
| Brand | {brand} |
| Model | {names} |
| Chip | {chip} |
| Android | {android} |

- Removes {remove} packages and asks about {caution} more; keeps {keep} on purpose.
- Leaves alone {unknown} packages of the maker with too little evidence, listed at the end of `packages.caution`.

## Good to know

Nothing yet: write here what this model does differently.
"""
_SPANISH = """# {title}

**[English](README.md)**

Borrador escrito por `run.py draft`, **sin probar todavía en una tele**. Casos anteriores más cercanos: {source}.

| | |
|---|---|
| Marca | {brand} |
| Modelo | {names} |
| Chip | {chip} |
| Android | {android} |

- Quita {remove} paquetes y pregunta por otros {caution}; deja {keep} a propósito.
- No toca {unknown} paquetes del fabricante sin pruebas bastantes, apuntados al final de `packages.caution`.

## Conviene saber

Aún nada: apunta aquí lo que este modelo haga distinto.
"""


def _readme(text: str, draft: Draft, facts: Facts, title: str) -> str:
    info = facts.info
    count = Counter(v.where for v in draft.verdicts.values())
    return text.format(
        title=title,
        source=", ".join(f"`{name}`" for name in draft.based_on[:6]) or "—",
        names=" · ".join(f"`{n}`" for n in dict.fromkeys((info["model"], info["name"], info["device"])) if n),
        unknown=len(draft.unknown),
        **{key: info[key] for key in ("brand", "chip", "android")},
        **{where: count[where] for where in ("remove", "caution", "keep")},
    )


def create(adb: Adb, info: Mapping[str, object], root: Path) -> dict[str, object]:
    """Lee la tele, escribe su perfil en root y dice en corto de dónde ha salido y cuánto tocaría."""
    profiles = known(root)
    about = {key: str(info[key]) for key in ("brand", "model", "name", "chip", "android", "abi")}
    facts = read(adb, about, cast("list[str]", info["apps"]), profiles)
    prop, value = match_of(facts)
    if not value or not facts.installed:
        raise Fail(1, tr("La tele no ha dicho qué modelo es ({prop} vacío): no se escribe el perfil", prop=prop))
    draft = make(facts, profiles, load_protected(ROOT / "lib" / "protected.list"))
    name = profile_id(facts, {p.id for p in profiles})
    for file, text in files(draft, facts, live_apps(profiles)).items():
        path = root / name / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    caution = Counter(v.cost or "none" for v in draft.verdicts.values() if v.where == "caution")
    return {
        "profile": name,
        "case": draft.case,
        "based_on": list(draft.based_on[:5]),
        "brand_tvs": draft.brand_tvs,
        "remove": sum(v.where == "remove" for v in draft.verdicts.values()),
        "caution": dict(caution),
        "keep": sum(v.where == "keep" for v in draft.verdicts.values()),
        "unknown": len(draft.unknown),
    }
