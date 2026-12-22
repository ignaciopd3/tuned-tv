"""run.py setup: deja el ordenador listo para el sistema de la tele elegida."""

from __future__ import annotations

import argparse

from tvopt.commands import Subparsers
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.platforms import PLATFORMS


def add(sub: Subparsers) -> None:
    parser = sub.add_parser("setup", help=tr("prepara este ordenador: instala solo lo que falta para esa tele"))
    parser.add_argument(
        "--for", dest="system", choices=tuple(PLATFORMS), default="android", help=tr("el sistema de la tele")
    )
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.setup import deps

    log = Log()
    try:
        for need in PLATFORMS[args.system].requires:
            deps.ENSURE[need](log)
    except Fail as e:
        log.error(str(e))
        return e.code
    return 0
