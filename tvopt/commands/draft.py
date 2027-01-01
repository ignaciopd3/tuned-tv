"""run.py draft: el perfil de un modelo nuevo, sacado de los casos anteriores. No cambia nada en la tele."""

from __future__ import annotations

import argparse
from collections import Counter

from tvopt.commands import Subparsers
from tvopt.core import current
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.core.output import emit
from tvopt.core.profile import ProfileError, profiles_dir
from tvopt.platforms.android.adb import Adb, AdbError


def add(sub: Subparsers) -> None:
    parser = sub.add_parser("draft", help=tr("escribe el perfil de un modelo nuevo a partir de los casos anteriores"))
    parser.add_argument("--serial", help=tr("ip:puerto de la tele (por defecto, la última detectada)"))
    parser.add_argument("--json", action="store_true", help=tr("salida corta en JSON"))
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.platforms.android import detect, draft_files

    log = Log(quiet=args.json)
    serial = current.serial(args.serial)
    if not serial:
        log.error(tr("Indica la tele con --serial <ip:puerto> o la variable TV_SERIAL"))
        return 2
    root = profiles_dir()
    try:
        adb = Adb(serial if ":" in serial or "." not in serial else f"{serial}:5555", warn=log.warn, info=log.info)
        adb.connect()
        info = detect.detect(adb, root)
        if info["profile"]:
            detect.remember(adb, info, log)
            said: dict[str, object] = {"profile": info["profile"], "case": "profile"}
            log.ok(tr("Ya hay un perfil para esta tele: {profile}", profile=info["profile"]))
        else:
            said = draft_files.create(adb, info, root)
            info = detect.detect(adb, root)
            detect.remember(adb, info, log)
            log.ok(tr("Perfil escrito en {path}; en la tele no se ha cambiado nada", path=root / str(said["profile"])))
    except (AdbError, ValueError) as e:
        log.error(str(e))
        return 1
    except (Fail, ProfileError) as e:
        log.error(str(e))
        return e.code if isinstance(e, Fail) else e.exit_code
    said["seen_before"] = info["seen_before"]
    if args.json:
        emit(said)
        return 0
    for key, value in said.items():
        print(f"{key:<12} {dict(value) if isinstance(value, Counter) else value}")  # pyright: ignore[reportUnknownArgumentType]
    return 0
