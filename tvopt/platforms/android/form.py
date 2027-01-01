"""Qué hay que preguntar de esta tele, según cómo está ahora. Solo lee.

Las preguntas las hace, en su ordenador o en su teléfono, quien prepara la tele: en la pantalla de la tele no sale nada.
Lo que ya está hecho o no existe en esta tele no se pregunta.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from tvopt.core import answers
from tvopt.core.log import Fail, Log
from tvopt.core.profile import load_env, profile_file
from tvopt.features import apps
from tvopt.platforms.android import engine
from tvopt.platforms.android.adb import Adb, AdbError

BLOCKING_DNS = "p2.freedns.controld.com"  # si el perfil no trae ninguno
_TV_APPS = (
    "cmd package query-activities --brief -a android.intent.action.MAIN -c android.intent.category.LEANBACK_LAUNCHER"
)
_HOME = "cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME"
_CEC_NAME = re.compile(r"logical_address: 0x(?!00\b)\S+.*?display_name: (.+?)(?= [a-z_]+: |$)", re.MULTILINE)
_READS = {
    "on": "pm list packages -e",
    "apps": _TV_APPS,
    "home": _HOME,
    "android": "getprop ro.build.version.release",
    "location": "settings get secure location_mode",
    "dns_mode": "settings get global private_dns_mode",
    "dns_host": "settings get global private_dns_specifier",
    "hdmi": "dumpsys hdmi_control",
}


def _activities(out: str) -> list[str]:
    return sorted({line.split("/")[0].strip() for line in out.splitlines() if "/" in line and " " not in line.strip()})


def _dns(mode: str, host: str) -> str:
    """off, auto (el de la red, cifrado si puede) o el servidor puesto."""
    return host if mode == "hostname" else "off" if mode in ("off", "null", "") else "auto"


def read(adb: Adb, pdir: Path, log: Log) -> dict[str, Any]:
    """{"ask": lo que decide la casa, "hdmi": lo que hay enchufado, "chosen": lo que ya eligió}."""
    env = load_env(pdir)
    everything = engine.load_wants(pdir, "all")
    engine.connect(adb, log)
    engine.check_device(adb, env, log)
    device = engine.device_of(adb, pdir, log)
    try:
        got = {name: out.strip() for name, out in adb.batch(_READS).items()}
    except AdbError as e:
        raise Fail(1, str(e)) from e
    on = {line.removeprefix("package:") for line in got.get("on", "").splitlines()}
    clean_home = profile_file(pdir, "launcher/config.json").is_file()
    ask: dict[str, Any] = {}

    base = answers.Answers(clean_home=clean_home)
    going = {level: on & set(engine.select(everything, False, base, level).pkgs) for level in answers.LEVELS}
    ask["level"] = {**{level: len(pkgs) for level, pkgs in going.items()}, "recommended": "moderate"}
    lost = {
        cost: sorted(p for p in on if everything.costs.get(p) == cost)
        for cost in ("voice", "cast", "updates", "remote", "access")
    }
    if keep := {cost: pkgs for cost, pkgs in lost.items() if pkgs}:
        ask["keep"] = keep
    launchable = [p for p in _activities(got.get("apps", "")) if p != engine.HOME_PKG]
    if clean_home:
        ask["clean_home"] = {"now": engine.HOME_PKG in _activities(got.get("home", ""))}
        ask["dock"] = {"apps": launchable, "go_if_left_out": [p for p in launchable if p in going["moderate"]]}
    now, ours = _dns(got.get("dns_mode", ""), got.get("dns_host", "")), _profile_dns(everything)
    ask["dns"] = {"now": now, "recommended": now if now not in ("off", "auto") else ours or BLOCKING_DNS}
    ask["privacy"] = _privacy(got, bool(keep.get("voice")))
    catalog = apps.load_catalog()
    ask["apps"] = {app.id: app.package in on for app in catalog.values()}
    return {
        "ask": ask,
        "hdmi": sorted(set(_CEC_NAME.findall(got.get("hdmi", "")))),
        "chosen": answers.to_dict(device.answers),
    }


def _profile_dns(wants: engine.Wants) -> str:
    return wants.sets.get("global private_dns_specifier", "")


def _privacy(got: dict[str, str], voice: bool) -> dict[str, str]:
    """Los interruptores que quedan por apagar. «?»: la tele no deja leerlo por ADB."""
    found: dict[str, str] = {}
    if re.match(r"1[2-9]|[2-9]\d", got.get("android", "")):  # el interruptor del micrófono llegó con Android 12
        found["microphone"] = "switch"
    elif voice:
        found["microphone"] = "only_without_voice"
    if got.get("location") != "0":
        found["location"] = "on"
    return {**found, "ads": "?", "usage": "?"}
