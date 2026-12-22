"""Qué tele es la conectada: modelo, chip, sistema, inicio, apps y el perfil que le toca. Solo lee."""

from __future__ import annotations

from pathlib import Path

from tvopt.adb.client import Adb
from tvopt.android_tv.launcher import device as launcher_device
from tvopt.core.device import SERIAL_PROPS, Device, fingerprint
from tvopt.core.profile import ProfileError, load_env

PROPS = {
    "brand": "ro.product.manufacturer",
    "model": "ro.product.model",
    "name": "ro.product.name",
    "device": "ro.product.device",
    "chip": "ro.board.platform",
    "android": "ro.build.version.release",
    "abi": "ro.product.cpu.abilist",
}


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
    """Los perfiles más parecidos, por chip y marca: el punto de partida para un modelo nuevo."""
    words = [w for w in (info["chip"].lower(), info["brand"].lower()) if w]
    scored = [(sum(w in f"{name} {env}".lower() for w in words), name) for name, env in known.items()]
    return [name for score, name in sorted(scored, key=lambda s: (-s[0], s[1])) if score]


def detect(adb: Adb, profiles_root: Path) -> dict[str, object]:
    known = profiles(profiles_root)
    wanted = sorted({*PROPS.values(), *SERIAL_PROPS, *(env["MATCH_PROP"] for env in known.values())})
    got = adb.batch({**{f"p{i}": f"getprop {name}" for i, name in enumerate(wanted)}, "apps": "pm list packages -3"})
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
        "user_apps": sorted(line.removeprefix("package:") for line in got.get("apps", "").splitlines() if line),
    }
