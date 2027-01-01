"""Qué tele es la conectada: modelo, chip, sistema, inicio, apps y el perfil que le toca. Solo lee."""

from __future__ import annotations

from pathlib import Path

from tvopt.core import current
from tvopt.core.device import SERIAL_PROPS, Device, fingerprint
from tvopt.core.log import Log
from tvopt.core.profile import ProfileError, load_env
from tvopt.features.launcher import device as launcher_device
from tvopt.platforms.android import memory
from tvopt.platforms.android.adb import Adb
from tvopt.platforms.android.draft import codes

PROPS = {
    "brand": "ro.product.manufacturer",
    "model": "ro.product.model",
    "name": "ro.product.name",
    "device": "ro.product.device",
    "chip": "ro.board.platform",
    "android": "ro.build.version.release",
    "abi": "ro.product.cpu.abilist",
}


# Lo que se abre desde el inicio de una tele, venga de fábrica (Netflix) o de la tienda.
_TV_APPS = (
    "cmd package query-activities --brief -a android.intent.action.MAIN -c android.intent.category.LEANBACK_LAUNCHER"
)


def _apps(out: str) -> set[str]:
    return {line.split("/")[0].strip() for line in out.splitlines() if "/" in line and " " not in line.strip()}


def _third(out: str) -> set[str]:
    return {line.removeprefix("package:") for line in out.splitlines() if line.startswith("package:")}


def profiles(root: Path) -> dict[str, dict[str, str]]:
    """profile.env de cada perfil; uno roto no impide detectar la tele (lo dice su propia prueba)."""
    found: dict[str, dict[str, str]] = {}
    for folder in sorted(root.iterdir()) if root.is_dir() else []:
        if folder.is_dir() and not folder.name.startswith(("_", ".")):
            try:
                found[folder.name] = load_env(folder)
            except ProfileError:
                continue
    return found


def similar(info: dict[str, str], known: dict[str, dict[str, str]]) -> list[str]:
    """Los perfiles más parecidos, por placa, chip y marca: el punto de partida para un modelo nuevo."""
    words = [w.lower() for w in (*codes(info), info["chip"], info["brand"]) if w]
    scored = [(sum(w in f"{name} {env}".lower() for w in words), name) for name, env in known.items()]
    return [name for score, name in sorted(scored, key=lambda s: (-s[0], s[1])) if score]


def detect(adb: Adb, profiles_root: Path) -> dict[str, object]:
    known = profiles(profiles_root)
    wanted = sorted({*PROPS.values(), *SERIAL_PROPS, *(env["MATCH_PROP"] for env in known.values())})
    reads = {f"p{i}": f"getprop {name}" for i, name in enumerate(wanted)}
    got = adb.batch({**reads, "apps": _TV_APPS, "third": "pm list packages -3"})
    props = {name: got.get(f"p{i}", "").strip() for i, name in enumerate(wanted)}
    info = {key: props[name] for key, name in PROPS.items()}
    profile = next((name for name, env in known.items() if props[env["MATCH_PROP"]] == env["MATCH_VALUE"]), None)
    device = Device(profile, fingerprint(props, adb.serial.split(":")[0])) if profile else None
    return {
        "platform": "fire_os" if info["brand"].lower() == "amazon" else "android",
        **info,
        "home": launcher_device.current_home(adb),
        "profile": profile,
        "similar": [] if profile else similar(info, known),
        "device": device.id if device else None,
        "seen_before": device is not None and device.path.is_dir(),
        "apps": sorted(_apps(got.get("apps", "")) or _third(got.get("third", ""))),
    }


def remember(adb: Adb, info: dict[str, object], log: Log) -> None:
    """La deja como la tele actual y trae lo que lleve encima de otro ordenador (sus copias y lo elegido)."""
    profile, device = info["profile"], info["device"]
    if profile and device:
        folder = Device(str(profile), str(device))
        memory.load(adb, folder, log)
        info["seen_before"] = folder.path.is_dir()
    current.save(adb.serial, str(profile) if profile else None, str(device) if device else None)
