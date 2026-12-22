"""run.py adb …: el adb de la herramienta sobre la tele actual, esté o no en el PATH."""

from __future__ import annotations

import subprocess

from tvopt.core import current
from tvopt.platforms.android.adb import adb_command

_NO_TV = {"connect", "devices", "disconnect", "kill-server", "mdns", "pair", "start-server", "version"}


def run(args: list[str]) -> int:
    """Sin interpretar nada: los argumentos van tal cual a adb, con -s <tele> si la orden es para una tele."""
    serial = current.serial()
    target = ["-s", serial] if serial and args and args[0] not in _NO_TV and args[0] != "-s" else []
    return subprocess.run([*adb_command(), *target, *args], check=False).returncode
