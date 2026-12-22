"""La copia que la tele lleva encima: con qué deshacer lo hecho y lo que se eligió, para cualquier ordenador.

Es la carpeta del aparato (~/.tv-opt/devices/<perfil>-<id>/) en un solo archivo dentro de la tele, que solo se lee por
ADB. Un restablecimiento de fábrica la borra, y entonces ya no hace falta. Al conectar se junta con lo de este
ordenador: las ejecuciones se suman y, de lo elegido, vale lo más nuevo.
"""

from __future__ import annotations

import os
import re
import tarfile
import tempfile
import zlib
from pathlib import Path

from tvopt.core.device import Device
from tvopt.core.i18n import tr
from tvopt.core.log import Log
from tvopt.platforms.android.adb import Adb, AdbError

REMOTE = "/data/local/tmp/tuned-tv.tgz"
_ORIGINAL = "backups/ORIGINAL"
_NEWEST = ("answers.json", "stock_home.txt", "launcher/config.json")
_RUN = r"backups/\d{8}-\d{6}(?:-\d+)?"
# Lo único que se acepta de la tele: nada de rutas que salgan de la carpeta.
_FILE_RE = re.compile(rf"(?:backups/medidas|{_RUN}(?:/\w[\w.-]*)?)/\w[\w.-]*")
_MAX_FILE = 16 << 20


def _write(path: Path, data: bytes, mtime: float) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    os.utime(part, (mtime, mtime))
    part.replace(path)


def _merge(tar: tarfile.TarFile, folder: Path) -> None:
    for member in tar:
        name = member.name
        if not member.isfile() or member.size > _MAX_FILE:
            continue
        target = folder / name
        if name == _ORIGINAL:  # el estado original es el de la primera ejecución, la hiciera quien la hiciera
            wanted = not target.is_file()
        elif name in _NEWEST:
            wanted = not target.is_file() or int(member.mtime) > int(target.stat().st_mtime)
        else:
            wanted = _FILE_RE.fullmatch(name) is not None and not target.exists()
        source = tar.extractfile(member)
        if source is None:
            continue
        if wanted:
            _write(target, source.read(), member.mtime)
        elif name == _ORIGINAL:
            theirs = source.read().decode("utf-8", "replace").strip()
            if re.fullmatch(_RUN, f"backups/{theirs}") and theirs < target.read_text(encoding="utf-8").strip():
                _write(target, f"{theirs}\n".encode(), member.mtime)


def load(adb: Adb, device: Device, log: Log) -> bool:
    """Trae lo que lleve la tele y falte aquí. False si lleva una copia que no se pudo leer (no hay que pisarla)."""
    try:
        if REMOTE not in adb.shell(f"ls {REMOTE} 2>/dev/null || echo no"):
            return True
        with tempfile.TemporaryDirectory(prefix="tvopt-") as tmp:
            local = Path(tmp) / "memory.tgz"
            if not adb.pull(REMOTE, local):
                raise AdbError(tr("No se pudo leer de la tele {path}", path=REMOTE))
            with tarfile.open(local, "r:gz") as tar:
                _merge(tar, device.path)
    except (AdbError, OSError, EOFError, tarfile.TarError, zlib.error) as e:
        log.warn(tr("No se pudo leer la copia que lleva la tele ({detail}): sigo con la de este ordenador", detail=e))
        return False
    return True


def _contents(device: Device) -> list[str]:
    """Lo que hace falta en otro ordenador: lo elegido, las medidas y las ejecuciones que cambiaron algo."""
    original = device.path / _ORIGINAL
    first = original.read_text(encoding="utf-8").strip() if original.is_file() else ""
    runs = [d for d in device.backups.glob("2*") if d.name == first or (d / "rollback.sh").is_file()]
    files = [device.path / name for name in (*_NEWEST, _ORIGINAL)]
    files += [f for folder in (device.backups / "medidas", *runs) for f in sorted(folder.rglob("*"))]
    names = [f.relative_to(device.path).as_posix() for f in files if f.is_file()]
    return [n for n in names if n in (*_NEWEST, _ORIGINAL) or _FILE_RE.fullmatch(n)]


def save(adb: Adb, device: Device, log: Log) -> bool:
    """Deja en la tele la copia al día, sin perder lo que hubiera puesto otro ordenador. Si no se puede, solo avisa."""
    if not load(adb, device, log):
        return False
    try:
        with tempfile.TemporaryDirectory(prefix="tvopt-") as tmp:
            local = Path(tmp) / "memory.tgz"
            with tarfile.open(local, "w:gz") as tar:
                for name in _contents(device):
                    info = tarfile.TarInfo(name)  # sin el usuario ni los permisos de este ordenador
                    stat = (device.path / name).stat()
                    info.size, info.mtime = stat.st_size, int(stat.st_mtime)
                    with (device.path / name).open("rb") as f:
                        tar.addfile(info, f)
            part = f"{REMOTE}.part"
            done = adb.push(local, part) and "listo" in adb.shell(
                f"chmod 600 {part} && mv -f {part} {REMOTE} && echo listo || echo no"
            )
    except (AdbError, OSError) as e:
        log.warn(tr("La tele no se queda con su copia ({detail}): solo se podrá deshacer aquí", detail=e))
        return False
    if done:
        log.info(tr("Copia para deshacer guardada también en la tele: sirve desde cualquier ordenador"))
    else:
        log.warn(tr("La tele no se queda con su copia ({detail}): solo se podrá deshacer aquí", detail="adb push"))
    return done
