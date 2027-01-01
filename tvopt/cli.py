"""Órdenes de tv-opt (run.py): cada una es un módulo de tvopt/commands/."""

from __future__ import annotations

import argparse
import io
import sys

from tvopt import __version__
from tvopt.commands import (
    adb,
    apps,
    check,
    choose,
    detect,
    draft,
    form,
    home,
    launcher,
    measure,
    results,
    scan,
    setup,
    stock_home,
)
from tvopt.core.i18n import localize_argparse, tr

COMMANDS = (setup, scan, detect, draft, form, choose, measure, results, launcher, stock_home, apps, check, home)


def build_parser() -> argparse.ArgumentParser:
    localize_argparse()
    parser = argparse.ArgumentParser(prog="run.py", description=tr("tv-opt: conectar, limpiar y optimizar teles"))
    parser.add_argument("--version", action="version", version=f"tv-opt {__version__}")
    sub = parser.add_subparsers(dest="orden", required=True, metavar=tr("orden"))
    # Estas dos no pasan por argparse (ver main): aquí solo salen en la ayuda.
    sub.add_parser(
        "motor", aliases=["engine"], help=tr("el motor: foto, auditoría, plan, aplicar y deshacer (motor --help)")
    )
    sub.add_parser("adb", help=tr("adb sobre la tele actual (adb shell …)"))
    for command in COMMANDS:
        command.add(sub)
    return parser


def _utf8_output() -> None:
    # La consola de Windows usa cp1252 por defecto y estropea los acentos y el «·» de los informes.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    _utf8_output()
    args = sys.argv[1:] if argv is None else argv
    if args[:1] in (["motor"], ["engine"]):
        # Todo lo que sigue es del motor, también --help: argparse no debe interpretarlo.
        from tvopt.platforms.android import engine

        return engine.main(args[1:])
    if args[:1] == ["adb"]:
        return adb.run(args[1:])
    parsed = build_parser().parse_args(args)
    return parsed.run(parsed)
