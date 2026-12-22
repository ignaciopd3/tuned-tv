"""run.py apps: instala o actualiza las apps del perfil (o las ids dadas), verificadas y con el inicio delante."""

from __future__ import annotations

import argparse

from tvopt.commands import Subparsers, profile_option, serial_option
from tvopt.core import current
from tvopt.core.i18n import tr
from tvopt.core.log import Log


def add(sub: Subparsers) -> None:
    parser = sub.add_parser(
        "apps", help=tr("instala o actualiza las apps del perfil, verificadas, sin tocar lo que ya tiene la tele")
    )
    profile_option(parser)
    parser.add_argument("ids", nargs="*", metavar="ID", help=tr("apps a instalar (por defecto, las de apps.conf)"))
    serial_option(parser)
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.features import apps

    log = Log()
    serial = current.serial(args.serial)
    if not serial:
        log.error(tr("Indica la tele con --serial <ip:puerto> o la variable TV_SERIAL"))
        return 2
    return apps.run(args.perfil, args.ids, serial, log)
