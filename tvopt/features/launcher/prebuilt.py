"""El launcher ya compilado: los APK de una Release de GitHub, con su huella fijada en launcher/prebuilt.json.

Ese archivo dice de qué fuentes salen (Source.content_id), quién los firma y el sha256 de cada uno. Si aquí se ha
cambiado un parche, o si el launcher de la tele lleva otra firma, no valen y se compila.
"""

from __future__ import annotations

import json
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.features.apk import ApkError, cert_digests
from tvopt.features.apps import AppError, Http
from tvopt.features.launcher.device import sha256
from tvopt.features.launcher.source import Source
from tvopt.platforms.android.adb import Adb

_HEX_RE = re.compile(r"[0-9a-f]{64}")
_URL_RE = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/releases/download/[\w.-]+")


@dataclass(frozen=True)
class Prebuilt:
    source: str
    url: str  # la carpeta de la Release
    cert: str
    apks: dict[str, str]  # módulo → sha256


def load(launcher_dir: Path, src: Source) -> Prebuilt | None:
    """Los APK publicados para estas mismas fuentes; None si no los hay."""
    path = launcher_dir / "prebuilt.json"
    if not path.is_file():
        return None
    bad = Fail(2, tr("{path} no es válido", path=path))
    try:
        raw: Any = json.loads(path.read_text(encoding="utf-8"))
        got = Prebuilt(
            str(raw["source"]), str(raw["url"]), str(raw["cert_sha256"]), cast("dict[str, str]", raw["apks"])
        )
    except (ValueError, KeyError, TypeError) as e:
        raise bad from e
    if got.source != src.content_id():
        return None
    hashes = [got.cert, *got.apks.values()]
    if not _URL_RE.fullmatch(got.url) or not all(_HEX_RE.fullmatch(str(h)) for h in hashes):
        raise bad
    if set(got.apks) != set(src.modules()):
        raise bad
    return got


def _certs(path: Path) -> set[str]:
    try:
        return cert_digests(path)
    except ApkError:
        return set()


def fits(adb: Adb, prebuilt: Prebuilt, packages: list[str]) -> bool:
    """Si la tele puede llevar estos APK: ninguno de los nuestros está ya instalado con otra firma."""
    paths = adb.batch({f"p{i}": f"pm path {pkg} 2>/dev/null | head -1 | cut -d: -f2" for i, pkg in enumerate(packages)})
    with tempfile.TemporaryDirectory(prefix="tvopt-apk-") as tmp:
        for name, remote in paths.items():
            if not remote.strip():
                continue
            local = Path(tmp) / f"{name}.apk"
            if not adb.pull(remote.strip(), local):
                raise Fail(1, tr("No se pudo leer de la tele {path}", path=remote.strip()))
            if _certs(local) != {prebuilt.cert}:
                return False
    return True


def fetch(prebuilt: Prebuilt, cache: Path, http: Http, log: Log) -> dict[str, Path]:
    """Los APK, de la caché o descargados; ninguno se usa si no es exactamente el fijado."""
    folder = cache / f"prebuilt-{prebuilt.source}"
    folder.mkdir(parents=True, exist_ok=True)
    found: dict[str, Path] = {}
    for module, want in prebuilt.apks.items():
        final, part = folder / f"{module}.apk", folder / f"{module}.part"
        if not final.is_file() or sha256(final) != want:
            log.info(tr("Descargo {name}", name=f"{module}.apk"))
            try:
                http.download(f"{prebuilt.url}/{module}.apk", part, None)
            except AppError as e:
                raise Fail(1, str(e)) from e
            if sha256(part) != want or _certs(part) != {prebuilt.cert}:
                part.unlink(missing_ok=True)
                raise Fail(
                    1, tr("{name} no es el fijado en launcher/prebuilt.json: no se instala", name=f"{module}.apk")
                )
            part.replace(final)
        found[module] = final
    log.ok(tr("Launcher ya compilado ({id}), comprobado", id=prebuilt.source))
    return found
