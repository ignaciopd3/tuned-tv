"""run.py scan: las teles que hay en la red de casa."""

from __future__ import annotations

import argparse

from tvopt.commands import Subparsers
from tvopt.core.i18n import tr
from tvopt.core.log import Log
from tvopt.core.output import emit


def add(sub: Subparsers) -> None:
    parser = sub.add_parser("scan", help=tr("busca teles en la red de casa, sin tocar nada"))
    parser.add_argument("--json", action="store_true", help=tr("salida corta en JSON"))
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.setup import scan

    network = scan.local_network()
    if network is None:
        Log().error(tr("Este ordenador no está en una red de casa: conéctalo a la misma red que la tele"))
        return 1
    found = scan.scan(str(ip) for ip in network.hosts())
    if args.json:
        emit([tv.as_dict() for tv in found])
        return 0
    for tv in found:
        state = tr("lista para conectar") if tv.ready else tr("falta activar la depuración")
        print(f"{tv.ip:<16} {tv.platform:<8} {tv.brand} {tv.model} · {state}")
    if not found:
        print(tr("No he encontrado ninguna tele: enciéndela y comprueba que está en esta red"))
    return 0
