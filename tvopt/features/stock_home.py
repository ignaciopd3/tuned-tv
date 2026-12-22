"""Pasar del inicio de serie al limpio y volver, comprobando siempre quién se queda con el botón Home."""

from __future__ import annotations

import re
from pathlib import Path

from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.features.launcher.device import LAUNCHER, current_home, parse_home
from tvopt.platforms.android.adb import Adb

_RESOLVE = "cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME"
_COMPONENT_RE = re.compile(r"^[A-Za-z0-9_.]+/[A-Za-z0-9_.$]+$")


def _component(adb: Adb) -> str:
    lines = [line.strip() for line in adb.shell(_RESOLVE).splitlines() if _COMPONENT_RE.match(line.strip())]
    return lines[-1] if lines else ""


def _give(adb: Adb, component: str) -> None:
    pkg = component.split("/")[0]
    adb.shell(f"pm enable --user 0 {pkg}; cmd package set-home-activity --user 0 {component}")


def off(adb: Adb, memory: Path, log: Log) -> None:
    """Deshabilita el inicio de serie; si Home no pasa al limpio, lo deja como estaba. Apunta en memory cuál era."""
    if not adb.shell(f"pm path {LAUNCHER}").startswith("package:"):
        raise Fail(1, tr("El inicio limpio no está instalado: antes, run.py launcher"))
    component = _component(adb)
    stock = parse_home(component)
    if stock == LAUNCHER:
        log.ok(tr("El inicio ya es el limpio"))
        return
    if not stock or stock == "android":  # «android»: el sistema preguntaría cuál abrir
        raise Fail(1, tr("No se pudo saber cuál es el inicio de serie: no se toca"))
    memory.parent.mkdir(parents=True, exist_ok=True)
    memory.write_text(component + "\n", encoding="utf-8", newline="\n")
    adb.shell(f"pm disable-user --user 0 {stock}")
    now = current_home(adb)
    if now != LAUNCHER:
        _give(adb, component)
        raise Fail(1, tr("Home pasó a {home} y no al inicio limpio: se ha vuelto al de serie", home=now or "?"))
    log.ok(tr("Inicio de serie ({pkg}) deshabilitado: Home abre el limpio", pkg=stock))


def on(adb: Adb, memory: Path, log: Log) -> None:
    """Devuelve Home al inicio de serie que se deshabilitó."""
    component = memory.read_text(encoding="utf-8").strip() if memory.is_file() else ""
    if not _COMPONENT_RE.match(component):
        raise Fail(1, tr("No consta qué inicio de serie se deshabilitó: el README del perfil dice cómo volver"))
    _give(adb, component)
    now = current_home(adb)
    if now != component.split("/")[0]:
        raise Fail(1, tr("Home sigue en {home}: elige el inicio de serie en los ajustes de la tele", home=now or "?"))
    log.ok(tr("Home vuelve a ser el inicio de serie ({pkg})", pkg=now))
