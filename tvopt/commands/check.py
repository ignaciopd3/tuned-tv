"""run.py check: lista ✓/✗ de lo que el perfil pide y la tele aún no tiene; solo lee. 0 si no hay ✗."""

from __future__ import annotations

import argparse

from tvopt.commands import Subparsers, names, profile_option, serial_option
from tvopt.core import current
from tvopt.core.answers import LEVELS
from tvopt.core.i18n import tr
from tvopt.core.log import Log


def add(sub: Subparsers) -> None:
    parser = sub.add_parser(
        "comprobar",
        aliases=["check"],
        help=tr("comprueba qué le falta a la tele de lo que pide el perfil, sin tocar nada"),
    )
    profile_option(parser)
    parser.add_argument(
        *names("--incluir-opcionales", "--include-caution"),
        dest="incluir_opcionales",
        action="store_true",
        help=tr("también lo opcional (packages.caution)"),
    )
    serial_option(parser)
    parser.add_argument("--level", choices=LEVELS, default="", help=tr("cuánto se limpia"))
    parser.add_argument("--json", action="store_true", help=tr("salida corta en JSON"))
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.platforms.android import check

    log = Log(quiet=args.json)
    serial = current.serial(args.serial)
    if not serial:
        log.error(tr("Indica la tele con --serial <ip:puerto> o la variable TV_SERIAL"))
        return 2
    return check.run(args.perfil, serial, args.incluir_opcionales, log, level=args.level, as_json=args.json)
