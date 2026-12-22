"""Dónde están los programas de fuera que usa la herramienta, los haya instalado run.py setup o no."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

from tvopt.core.device import home


def tools_dir() -> Path:
    return home() / "tools"


def adb_name() -> str:
    return "adb.exe" if sys.platform == "win32" else "adb"


def find_adb() -> str | None:
    """El adb que ya hay: ADB, el del PATH o el instalado por run.py setup."""
    forced = os.environ.get("ADB")
    if forced:
        return forced
    own = tools_dir() / "platform-tools" / adb_name()
    return shutil.which("adb") or (str(own) if own.is_file() else None)
