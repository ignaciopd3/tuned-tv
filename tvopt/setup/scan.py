"""Busca teles en la red de casa: qué puertos contestan y lo que cada una dice de sí misma. Solo lee."""

from __future__ import annotations

import asyncio
import ipaddress
import json
import socket
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Any, cast

ADB, CAST, SAMSUNG, LG = 5555, 8008, 8001, 3000
LG_DEV = 9922  # el SSH que abre la app Developer Mode
PORTS = (ADB, CAST, SAMSUNG, LG, LG_DEV)
PATHS = {CAST: "/setup/eureka_info?params=name,device_info", SAMSUNG: "/api/v2/", LG: "/"}
_CONNECT_SECS = 0.8
_READ_SECS = 2.0
_PARALLEL = 200
_MAX_BODY = 64 * 1024


@dataclass(frozen=True)
class Found:
    ip: str
    platform: str  # android (también Fire OS: se sabe al conectar), tizen, webos
    brand: str
    model: str
    ready: bool  # la depuración (o el modo desarrollador) ya está abierta

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def local_network() -> ipaddress.IPv4Network | None:
    """La red /24 de este ordenador; None si no está en una red privada."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("192.0.2.1", 9))  # no envía nada: solo elige la interfaz de salida
            ip = ipaddress.IPv4Address(probe.getsockname()[0])
        except OSError:
            return None
    if not ip.is_private or ip.is_loopback or ip.is_link_local:
        return None
    return ipaddress.IPv4Network(f"{ip}/24", strict=False)


def _object(value: object) -> dict[str, Any]:
    return cast("dict[str, Any]", value) if isinstance(value, dict) else {}


def _json(body: str) -> dict[str, Any]:
    try:
        return _object(json.loads(body))
    except ValueError:
        return {}


def _text(value: object) -> str:
    """Un texto que manda otro aparato: corto, en una línea y sin caracteres de control."""
    return "".join(c for c in str(value or "") if c.isprintable())[:60]


def identify(ip: str, answers: dict[int, str]) -> Found | None:
    """Qué tele es según los puertos abiertos y sus respuestas; None si no parece una tele."""
    samsung = _object(_json(answers.get(SAMSUNG, "")).get("device"))
    if samsung:
        return Found(ip, "tizen", "Samsung", _text(samsung.get("modelName")), samsung.get("developerMode") == "1")
    if answers.get(LG, "").strip() == "Hello world":
        return Found(ip, "webos", "LG", "", LG_DEV in answers)
    info = _json(answers.get(CAST, ""))
    device = _object(info.get("device_info"))
    screen = _object(device.get("capabilities")).get("display_supported", True)
    if ADB in answers or (device and screen):
        brand, model = _text(device.get("manufacturer")), _text(device.get("model_name") or info.get("name"))
        return Found(ip, "android", brand, model, ADB in answers)
    return None


async def _ask(ip: str, port: int) -> str | None:
    """None si el puerto está cerrado; si no, el cuerpo de su respuesta HTTP («» en ADB)."""
    try:
        reader, writer = await asyncio.wait_for(asyncio.open_connection(ip, port), _CONNECT_SECS)
    except (OSError, TimeoutError):
        return None
    raw = b""
    try:
        if port in PATHS:
            writer.write(f"GET {PATHS[port]} HTTP/1.0\r\nHost: {ip}\r\n\r\n".encode())
            await writer.drain()
            async with asyncio.timeout(_READ_SECS):
                while len(raw) < _MAX_BODY and (chunk := await reader.read(8192)):
                    raw += chunk
    except (OSError, TimeoutError):
        pass  # vale lo leído hasta aquí
    finally:
        writer.close()
    return raw.decode("utf-8", "replace").partition("\r\n\r\n")[2]


async def _scan(ips: Iterable[str]) -> list[Found]:
    gate = asyncio.Semaphore(_PARALLEL)

    async def one(ip: str, port: int) -> tuple[str, int, str | None]:
        async with gate:
            return ip, port, await _ask(ip, port)

    hosts: dict[str, dict[int, str]] = {}
    for ip, port, body in await asyncio.gather(*(one(ip, port) for ip in ips for port in PORTS)):
        if body is not None:
            hosts.setdefault(ip, {})[port] = body
    return [tv for ip, answers in hosts.items() if (tv := identify(ip, answers))]


def scan(ips: Iterable[str]) -> list[Found]:
    return asyncio.run(_scan(ips))
