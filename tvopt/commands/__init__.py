"""Las órdenes de run.py, una por archivo: cada una con add(sub) y run(args)."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from tvopt.core import current
from tvopt.core.i18n import language, tr

if TYPE_CHECKING:
    Subparsers = argparse._SubParsersAction[argparse.ArgumentParser]  # pyright: ignore[reportPrivateUsage]
else:
    Subparsers = object


def names(spanish: str, english: str) -> tuple[str, str]:
    """Las dos formas de una opción valen siempre; la ayuda enseña primero la del idioma de quien la lee."""
    return (english, spanish) if language() == "en" else (spanish, english)


def profile_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        *names("--perfil", "--profile"),
        dest="perfil",
        metavar=tr("PERFIL"),
        default=current.profile(),
        help=tr("perfil de la tele (carpeta de profiles/)"),
    )


def serial_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--serial", help=tr("ip:puerto de la tele (por defecto, la variable TV_SERIAL)"))
