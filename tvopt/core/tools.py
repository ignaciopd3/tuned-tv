"""Dónde están los programas de fuera que usa la herramienta, los haya instalado run.py setup o no."""

from __future__ import annotations

import functools
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from tvopt.core.device import home

OLDEST_ADB = 39  # 1.0.39 (2017). La 1.0.32 corta las órdenes largas («service name too long») y rompe la medida


def tools_dir() -> Path:
    return home() / "tools"


def adb_name() -> str:
    return "adb.exe" if sys.platform == "win32" else "adb"


@functools.cache
def adb_release(path: str) -> int | None:
    """El 41 de «Android Debug Bridge version 1.0.41»; None si no se sabe."""
    try:
        said = subprocess.run([path, "version"], capture_output=True, text=True, timeout=10, check=False).stdout
    except OSError, subprocess.SubprocessError:
        return None
    found = re.search(r"version 1\.0\.(\d+)", said)
    return int(found.group(1)) if found else None


def find_adb() -> str | None:
    """El adb que ya hay: ADB, el del PATH si no es demasiado viejo, o el instalado por run.py setup."""
    forced = os.environ.get("ADB")
    if forced:
        return forced
    own = tools_dir() / "platform-tools" / adb_name()
    in_path = shutil.which("adb")
    if in_path and (adb_release(in_path) or OLDEST_ADB) >= OLDEST_ADB:
        return in_path
    return str(own) if own.is_file() else None
