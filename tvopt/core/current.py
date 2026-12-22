"""La tele con la que se está trabajando (~/.tv-opt/current.json): así las órdenes no repiten --serial ni --profile."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import cast

from tvopt.core.device import Device, home


def _path() -> Path:
    return home() / "current.json"


def _load() -> dict[str, str]:
    try:
        data: object = json.loads(_path().read_text(encoding="utf-8"))
    except (OSError, ValueError, RuntimeError):  # RuntimeError: un entorno sin carpeta de usuario
        return {}
    return {k: str(v) for k, v in cast("dict[str, object]", data).items() if v} if isinstance(data, dict) else {}


def save(serial: str, profile: str | None, device_id: str | None = None) -> None:
    _path().parent.mkdir(parents=True, exist_ok=True)
    _path().write_text(json.dumps({"serial": serial, "profile": profile, "device": device_id}), encoding="utf-8")


def serial(given: str | None = None) -> str:
    """--serial, la variable TV_SERIAL o la última tele detectada; «» si no hay ninguna."""
    return given or os.environ.get("TV_SERIAL") or _load().get("serial", "")


def profile() -> str:
    return _load().get("profile", "")


def device() -> Device | None:
    """La carpeta de la última tele detectada, si tiene perfil."""
    data = _load()
    return Device(data["profile"], data["device"]) if data.get("profile") and data.get("device") else None
