"""Las dependencias de cada sistema, instaladas en ~/.tv-opt/tools: sin permisos de administrador ni tocar el PATH."""

from __future__ import annotations

import hashlib
import io
import platform
import shutil
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.core.tools import adb_name, find_adb, tools_dir

GOOGLE = "https://dl.google.com/android/repository/"
INDEX = GOOGLE + "repository2-3.xml"
LICENSE = "https://developer.android.com/studio/terms"
STABLE = "channel-0"
_HOST_OS = {"win32": "windows", "darwin": "macosx"}
_MAX_BYTES = 64 * 1024 * 1024
Fetch = Callable[[str], bytes]


@dataclass(frozen=True)
class Archive:
    url: str
    sha1: str
    version: str


def fetch(url: str) -> bytes:
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            data: bytes = response.read(_MAX_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise Fail(1, tr("No se pudo descargar {url}: {e}", url=url, e=e)) from e
    if len(data) > _MAX_BYTES:
        raise Fail(1, tr("La descarga supera {mb} MB", mb=_MAX_BYTES // 1024 // 1024))
    return data


def platform_tools(index: bytes, platform: str = sys.platform) -> Archive:
    """La versión estable de platform-tools para este sistema, según el índice de Google."""
    host = _HOST_OS.get(platform, "linux")
    for package in ET.fromstring(index).iter("remotePackage"):
        channel = package.find("channelRef")
        if package.get("path") != "platform-tools" or channel is None or channel.get("ref") != STABLE:
            continue
        version = ".".join(package.findtext(f"revision/{part}", "0") for part in ("major", "minor", "micro"))
        for archive in package.iter("archive"):
            name, sha1 = archive.findtext("complete/url", ""), archive.findtext("complete/checksum", "")
            if archive.findtext("host-os") == host and name and sha1 and "/" not in name:
                return Archive(GOOGLE + name, sha1, version)
    raise Fail(1, tr("El índice de Google no trae platform-tools para este sistema"))


def unpack(data: bytes, target: Path) -> None:
    """Descomprime en una carpeta provisional y la cambia de nombre al final: nunca queda a medias."""
    partial = target.with_name(target.name + ".partial")
    shutil.rmtree(partial, ignore_errors=True)
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            archive.extractall(partial)  # zipfile quita «..» y las rutas absolutas
    except zipfile.BadZipFile as e:
        raise Fail(1, tr("La descarga está dañada: {e}", e=e)) from e
    roots = list(partial.iterdir())
    inner = roots[0] if len(roots) == 1 and roots[0].is_dir() else partial
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(target, ignore_errors=True)
    inner.rename(target)
    shutil.rmtree(partial, ignore_errors=True)


def ensure_adb(log: Log, get: Fetch = fetch) -> str:
    """adb, el que haya o el de Google, comprobado con la suma que publica."""
    found = find_adb()
    if found:
        log.ok(tr("adb: ya está ({path})", path=found))
        return found
    if sys.platform == "linux" and platform.machine().lower() not in ("x86_64", "amd64"):
        # Google solo lo publica para PC: en un móvil o una Raspberry se descargaría uno que no arranca.
        raise Fail(1, tr("Falta adb, y Google no lo publica para este procesador. Instálalo con: sudo apt install adb"))
    archive = platform_tools(get(INDEX))
    log.info(tr("Descargo adb {version} de Google (licencia: {url})", version=archive.version, url=LICENSE))
    data = get(archive.url)
    if hashlib.sha1(data).hexdigest() != archive.sha1:
        raise Fail(1, tr("La suma de {url} no coincide: no se instala", url=archive.url))
    target = tools_dir() / "platform-tools"
    unpack(data, target)
    adb = target / adb_name()
    adb.chmod(0o755)
    log.ok(tr("adb: instalado en {path}", path=adb))
    return str(adb)


# Lo que puede pedir un sistema en Platform.requires.
ENSURE: dict[str, Callable[[Log], str]] = {"adb": ensure_adb}
