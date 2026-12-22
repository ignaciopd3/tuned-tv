"""run.py detect: conecta, dice qué tele es y la deja como la tele actual."""

from __future__ import annotations

import argparse

from tvopt.commands import Subparsers
from tvopt.core import current
from tvopt.core.device import Device
from tvopt.core.i18n import tr
from tvopt.core.log import Log
from tvopt.core.output import emit
from tvopt.core.profile import profiles_dir
from tvopt.platforms.android.adb import Adb, AdbError


def add(sub: Subparsers) -> None:
    parser = sub.add_parser("detect", help=tr("conecta con la tele y dice qué modelo es y qué perfil le toca"))
    parser.add_argument("--serial", help=tr("ip:puerto de la tele (por defecto, la variable TV_SERIAL)"))
    parser.add_argument("--json", action="store_true", help=tr("salida corta en JSON"))
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.platforms.android import detect, memory

    log = Log()
    serial = current.serial(args.serial)
    if not serial:
        log.error(tr("Indica la tele con --serial <ip:puerto> o la variable TV_SERIAL"))
        return 2
    try:
        adb = Adb(serial if ":" in serial or "." not in serial else f"{serial}:5555", warn=log.warn, info=log.info)
        adb.connect()
        info = detect.detect(adb, profiles_dir())
        if info["profile"] and info["device"]:
            folder = Device(str(info["profile"]), str(info["device"]))
            memory.load(adb, folder, log)
            info["seen_before"] = folder.path.is_dir()
    except (AdbError, ValueError) as e:
        log.error(str(e))
        return 1
    profile, device = info["profile"], info["device"]
    current.save(adb.serial, str(profile) if profile else None, str(device) if device else None)
    if args.json:
        emit(info)
        return 0
    for key, value in info.items():
        print(f"{key:<12} {', '.join(map(str, value)) if isinstance(value, list) else value}")  # pyright: ignore[reportUnknownArgumentType, reportUnknownVariableType]
    return 0
