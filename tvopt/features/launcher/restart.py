"""Reiniciar el inicio sin perder los botones del mando.

Un cierre forzado le quita al launcher sus servicios de accesibilidad, y algunos firmwares los vuelven a quitar poco
después: se reponen y se comprueba que siguen enganchados.

Adaptado de tools/theme_restart.py de cleanyourtv, Copyright (c) 2026 Gathin, licencia MIT (launcher/CREDITS.md).
"""

from __future__ import annotations

import re
import shlex
import time
from collections.abc import Callable, Mapping

from tvopt.core.i18n import tr
from tvopt.core.log import Fail
from tvopt.platforms.android.adb import Adb, AdbError

PACKAGE = "com.gathin.tvhome"
SERVICES = "enabled_accessibility_services"
FLAG = "accessibility_enabled"
ACTION = "android.accessibilityservice.AccessibilityService"
_REFUSED_RE = re.compile(r"(?mi)^\s*(Error:|Permission Denial:|Security exception:)")


def _shell(adb: Adb, command: str) -> str:
    code, output = adb.shell_rc(f"{{ {command}; }} 2>&1", timeout=30)  # «am» cuenta algunos errores solo por stderr
    if code != 0 or _REFUSED_RE.search(output):
        raise Fail(1, tr("La tele rechazó una orden al reiniciar el inicio: {detail}", detail=output.strip()[:200]))
    return output.strip()


def components(value: str) -> dict[str, str]:
    """La lista de servicios de accesibilidad: nombre completo → como está escrito en el ajuste."""
    found: dict[str, str] = {}
    for item in value.split(":") if value not in ("", "null") else ():
        if not re.fullmatch(r"[A-Za-z0-9_.]+/[A-Za-z0-9_.$]+", item):
            raise Fail(1, tr("No se pudo leer la lista de servicios de accesibilidad"))
        package, name = item.split("/", 1)
        found.setdefault(f"{package}/{package + name if name.startswith('.') else name}", item)
    return found


def bound_services(output: str, user: int) -> set[str]:
    """Los servicios que el sistema tiene enganchados de verdad: que uno esté en marcha no basta."""
    found: set[str] = set()
    for block in re.split(r"(?m)^\s*\* ServiceRecord\{", output)[1:]:
        header = re.match(r"[^\n]*?\bu(\d+) ([A-Za-z0-9_.$]+/[A-Za-z0-9_.$]+)\}", block)
        if not header or int(header[1]) != user or not re.search(r"(?m)^\s*app=ProcessRecord\{", block):
            continue
        for part in re.split(r"(?m)^\s*\* IntentBindRecord\{", block)[1:]:
            binding = part.split("All Connections:", 1)[0]  # es otra sección: sus clientes no cuentan
            intent = re.search(r"(?m)^\s*intent=\{([^}\n]*)}", binding)
            component = re.search(r"\bcmp=([A-Za-z0-9_.$]+/[A-Za-z0-9_.$]+)", intent[1]) if intent else None
            action = re.search(r"\bact=(\S+)", intent[1]) if intent else None
            if (
                component
                and components(component[1]).keys() == components(header[2]).keys()
                and (not action or action[1] == ACTION)
                and re.search(r"(?m)^\s*binder=(?!null(?:\s|$))\S+", binding)
                and re.search(r"\brequested=true received=true hasBound=true\b", binding)
                and re.search(r"Client AppBindRecord\{[^\n]*ProcessRecord\{[^}\n]*:system/1000}", binding)
            ):
                found.update(components(header[2]))
                break
    return found


def _settings(user: int, services: Mapping[str, str], flag: int) -> str:
    value = shlex.quote(":".join(services.values()))
    return f"settings --user {user} put secure {SERVICES} {value} && settings --user {user} put secure {FLAG} {flag}"


def _cycle(adb: Adb, user: int, saved: Mapping[str, str]) -> None:
    """Apaga y enciende la accesibilidad desde la propia tele: si se corta la red, no se queda apagada."""
    _shell(
        adb,
        f"cyt_restore() {{ {_settings(user, saved, 1)}; }}; trap cyt_restore EXIT; "
        f"trap 'cyt_restore; exit 1' HUP INT TERM; {_settings(user, {}, 0)} && sleep 2; "
        "cyt_rc=$?; cyt_restore; cyt_restore_rc=$?; trap - EXIT HUP INT TERM; "
        '[ "$cyt_rc" -eq 0 ] && [ "$cyt_restore_rc" -eq 0 ]',
    )


def restart(adb: Adb, pause: Callable[[float], None] = time.sleep) -> None:
    """Cierra y abre el inicio y deja la accesibilidad como estaba, con los servicios del mando enganchados."""
    text = _shell(adb, "am get-current-user")
    if not text.isdecimal():
        raise Fail(1, tr("No se pudo saber el usuario de la tele"))
    user = int(text)

    def get(key: str) -> str:
        return _shell(adb, f"settings --user {user} get secure {key}")

    saved = components(get(SERVICES))
    enabled = get(FLAG)
    if enabled not in ("0", "1", "null"):
        raise Fail(1, tr("No se pudo leer la lista de servicios de accesibilidad"))
    helpers = {c for c in saved if c.split("/", 1)[0] == PACKAGE}
    home = _shell(
        adb,
        f"cmd package resolve-activity --brief --user {user}"
        " -a android.intent.action.MAIN -c android.intent.category.HOME",
    )
    ours = home.splitlines()[-1:] and home.splitlines()[-1].startswith(f"{PACKAGE}/")
    start = "-a android.intent.action.MAIN -c android.intent.category.HOME" if ours else f"-n {PACKAGE}/.MainActivity"
    try:
        _shell(adb, f"am force-stop --user {user} {PACKAGE}")
        _shell(adb, f"am start --user {user} {start}")
        if not helpers:
            return
        if enabled != "1":  # apagada a propósito: así se queda
            _shell(adb, _settings(user, saved, 0))
            return
        pause(1)  # Android quita los servicios del cierre forzado un instante después
        for _ in range(3):
            saved.update(components(get(SERVICES)))  # y los que otra app haya añadido mientras tanto
            _shell(adb, _settings(user, saved, 1))
            pause(1)  # Xiaomi necesita un cambio de verdad en la lista antes de vaciarla
            _cycle(adb, user, saved)  # y TCL, dos segundos apagada
            if _stay_bound(adb, user, saved, helpers, get, pause):
                return
        raise Fail(1, tr("El inicio se reinició, pero los botones del mando no quedaron activos: mira Accesibilidad"))
    except (Fail, AdbError, KeyboardInterrupt):
        if helpers:  # un fallo o un Ctrl-C no puede dejar el mando sin sus servicios
            _shell(adb, _settings(user, saved, 1 if enabled == "1" else 0))
        raise


def _stay_bound(
    adb: Adb,
    user: int,
    saved: dict[str, str],
    helpers: set[str],
    get: Callable[[str], str],
    pause: Callable[[float], None],
) -> bool:
    """Tres lecturas buenas seguidas: Chromecast los engancha y los vuelve a quitar al momento."""
    stable = 0
    for _ in range(7):
        pause(1)
        current = components(get(SERVICES))
        saved.update(current)
        bound = bound_services(_shell(adb, f"dumpsys activity services {PACKAGE}"), user)
        good = saved.keys() <= current.keys() and get(FLAG) == "1" and helpers <= bound
        stable = stable + 1 if good else 0
        if stable == 3:
            return True
    return False
