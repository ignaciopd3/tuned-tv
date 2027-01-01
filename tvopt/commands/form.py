"""run.py form: qué hay que preguntar de la tele actual, según cómo está. Solo lee."""

from __future__ import annotations

import argparse

from tvopt.commands import Subparsers, profile_option, serial_option
from tvopt.core import current
from tvopt.core.answers import ASKED
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.core.output import emit
from tvopt.core.profile import ProfileError


def add(sub: Subparsers) -> None:
    parser = sub.add_parser(
        "form", aliases=["cuestionario"], help=tr("qué hay que decidir en esta tele, según cómo está; solo lee")
    )
    profile_option(parser)
    serial_option(parser)
    parser.add_argument("--json", action="store_true", help=tr("salida corta en JSON"))
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.platforms.android import engine, form
    from tvopt.platforms.android.adb import Adb

    log = Log(quiet=args.json)
    serial, device = current.serial(args.serial), current.device()
    if not serial or device is None:
        log.error(tr("No hay tele actual con perfil: ejecuta run.py detect"))
        return 2
    try:
        said = form.read(Adb(serial, warn=log.warn, info=log.info), engine.profile_dir(args.perfil), log)
    except ValueError as e:
        log.error(str(e))
        return 2
    except (Fail, ProfileError) as e:
        log.error(str(e))
        return e.code if isinstance(e, Fail) else e.exit_code
    device.path.mkdir(parents=True, exist_ok=True)
    (device.path / ASKED).write_text(" ".join(said["ask"]), encoding="utf-8")
    if args.json:
        emit(said)
        return 0
    for name, what in said["ask"].items():
        print(f"--{name.replace('_', '-'):<12} {what}")
    print(tr("Guarda lo elegido con run.py choose y esas opciones"))
    return 0
