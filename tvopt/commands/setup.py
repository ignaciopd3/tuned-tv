"""run.py setup: deja el ordenador listo para el sistema de la tele elegida."""

from __future__ import annotations

import argparse

from tvopt.commands import Subparsers
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log

SYSTEMS = ("android", "fire_os")


def add(sub: Subparsers) -> None:
    parser = sub.add_parser("setup", help=tr("prepara este ordenador: instala solo lo que falta para esa tele"))
    parser.add_argument("--for", dest="system", choices=SYSTEMS, default="android", help=tr("el sistema de la tele"))
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.setup import deps

    log = Log()
    try:
        deps.ensure_adb(log)
    except Fail as e:
        log.error(str(e))
        return e.code
    return 0
