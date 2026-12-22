"""Catálogo de apps de terceros (apps/catalog.json) y la lista de cada perfil (apps.conf).

Cada app lleva fijados su paquete y la huella SHA-256 del certificado de su autor: solo se instala un APK que
coincida con ambos. Aquí se carga y valida el catálogo, y se busca, descarga y verifica el APK; instalar vive
en otro módulo.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import re
import urllib.request
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, cast
from urllib.parse import urlparse

from tvopt.core.answers import Answers
from tvopt.core.device import known
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.core.profile import ProfileError, load_env, profile_file
from tvopt.features.apk import ApkError, cert_digests, package_name
from tvopt.features.launcher import device
from tvopt.platforms.android import engine
from tvopt.platforms.android.adb import Adb, AdbError

ROOT = Path(__file__).resolve().parent.parent.parent
CATALOG = ROOT / "apps" / "catalog.json"
SHA256_RE = re.compile(r"[0-9a-f]{64}")
REPO_RE = re.compile(r"(?!\.+/)[\w.-]+/(?!\.+$)[\w.-]+", re.ASCII)
MAX_BYTES = 200 * 1024 * 1024


@dataclass(frozen=True)
class GithubSource:
    repo: str
    tag: str
    asset: str  # regex con un único grupo: el número de versión, para elegir el más nuevo


@dataclass(frozen=True)
class UrlSource:
    url: str
    host: str


@dataclass(frozen=True)
class App:
    id: str
    package: str
    name: dict[str, str]
    description: dict[str, str]
    cert_sha256: str
    source: GithubSource | UrlSource


def _bad(app_id: str, why: str) -> ProfileError:
    return ProfileError(tr("Catálogo de apps, «{app}»: {why}", app=app_id, why=why))


def _text(app_id: str, raw: Any, field: str) -> str:
    if not isinstance(raw, str) or not raw:
        raise _bad(app_id, tr("falta o es inválido el campo {field}", field=field))
    return raw


def _texts(app_id: str, raw: Any, field: str) -> dict[str, str]:
    if not isinstance(raw, dict):
        raise _bad(app_id, tr("falta o es inválido el campo {field}", field=field))
    texts = cast("dict[str, Any]", raw)
    return {lang: _text(app_id, texts.get(lang), f"{field}.{lang}") for lang in ("en", "es")}


def _source(app_id: str, raw: Any) -> GithubSource | UrlSource:
    if not isinstance(raw, dict):
        raise _bad(app_id, tr("falta o es inválido el campo {field}", field="source"))
    raw = cast("dict[str, Any]", raw)
    kind = raw.get("type")
    if kind == "github":
        asset = _text(app_id, raw.get("asset"), "source.asset")
        try:
            groups = re.compile(asset).groups
        except re.error:
            raise _bad(app_id, tr("source.asset no es una expresión regular válida")) from None
        if groups != 1:
            raise _bad(app_id, tr("source.asset debe tener exactamente un grupo de captura"))
        repo = _text(app_id, raw.get("repo"), "source.repo")
        if not REPO_RE.fullmatch(repo):
            raise _bad(app_id, tr("source.repo debe ser propietario/nombre"))
        return GithubSource(repo, _text(app_id, raw.get("tag"), "source.tag"), asset)
    if kind == "url":
        url, host = _text(app_id, raw.get("url"), "source.url"), _text(app_id, raw.get("host"), "source.host")
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname != host:
            raise _bad(app_id, tr("source.url debe ser https y estar en source.host"))
        return UrlSource(url, host)
    raise _bad(app_id, tr("tipo de origen desconocido: {kind}", kind=str(kind)))


def load_catalog(path: Path = CATALOG) -> dict[str, App]:
    """Lee y valida el catálogo; ProfileError si falta un campo o algo no cuadra."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ProfileError(tr("No se pudo leer el catálogo de apps {path}: {e}", path=path, e=e)) from e
    if not isinstance(raw, dict):
        raise ProfileError(tr("El catálogo de apps {path} no es un objeto JSON", path=path))
    catalog: dict[str, App] = {}
    for app_id, entry in cast("dict[str, Any]", raw).items():
        if not isinstance(entry, dict):
            raise _bad(app_id, tr("no es un objeto"))
        entry = cast("dict[str, Any]", entry)
        cert = _text(app_id, entry.get("cert_sha256"), "cert_sha256")
        if not SHA256_RE.fullmatch(cert):
            raise _bad(app_id, tr("cert_sha256 debe tener 64 caracteres hexadecimales en minúsculas"))
        catalog[app_id] = App(
            app_id,
            _text(app_id, entry.get("package"), "package"),
            _texts(app_id, entry.get("name"), "name"),
            _texts(app_id, entry.get("description"), "description"),
            cert,
            _source(app_id, entry.get("source")),
        )
    return catalog


def load_wanted(profile_dir: Path, catalog: Mapping[str, App]) -> list[App]:
    """Las apps de apps.conf del perfil (un id por línea; # comenta). Sin archivo, ninguna."""
    path = profile_file(profile_dir, "apps.conf")
    if not path.is_file():
        return []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError) as e:
        raise ProfileError(tr("No se pudo leer {path}: {e}", path=path, e=e)) from e
    wanted: list[App] = []
    for n, line in enumerate(lines, 1):
        app_id = line.split("#", 1)[0].strip()
        if not app_id:
            continue
        if app_id not in catalog:
            raise ProfileError(tr("{path}:{n}: app desconocida: {app}", path=path, n=n, app=app_id))
        if catalog[app_id] not in wanted:
            wanted.append(catalog[app_id])
    return wanted


def chosen(wanted: list[App], answers: Answers, catalog: Mapping[str, App]) -> list[App]:
    """Las apps que eligió la casa, si eligió; si no, las del perfil."""
    if answers.apps is None:
        return wanted
    unknown = [i for i in answers.apps if i not in catalog]
    if unknown:
        raise ProfileError(tr("App desconocida: {app}", app=", ".join(unknown)))
    return [catalog[i] for i in dict.fromkeys(answers.apps)]


class AppError(Exception):
    """El APK no se pudo conseguir o no es el que fija el catálogo."""


class Http(Protocol):
    def json(self, url: str) -> Any: ...

    def download(self, url: str, dest: Path, host: str | None) -> None:
        """Descarga a dest. Con host, cualquier redirección fuera de ese dominio lanza AppError."""
        ...


class _HostRedirects(urllib.request.HTTPRedirectHandler):
    def __init__(self, host: str | None) -> None:
        self.host = host

    def redirect_request(self, req: Any, fp: Any, code: Any, msg: Any, headers: Any, newurl: str) -> Any:
        target = urlparse(newurl)
        if target.scheme != "https" or (self.host is not None and target.hostname != self.host):
            raise AppError(tr("Redirección a otro dominio ({host}); se rechaza", host=target.hostname or newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _net_error(url: str, e: Exception) -> AppError:
    return AppError(tr("No se pudo descargar {url}: {e}", url=url, e=e))


class UrllibHttp:
    """Http real: https con User-Agent propio y redirecciones comprobadas."""

    def _open(self, url: str, host: str | None) -> Any:
        opener = urllib.request.build_opener(_HostRedirects(host))
        req = urllib.request.Request(url, headers={"User-Agent": "tuned-tv"})
        try:
            return opener.open(req, timeout=30)
        except (OSError, http.client.HTTPException) as e:
            raise _net_error(url, e) from e

    def json(self, url: str) -> Any:
        with self._open(url, "api.github.com") as r:
            try:
                return json.loads(r.read(MAX_BYTES))
            except (OSError, http.client.HTTPException) as e:
                raise _net_error(url, e) from e
            except ValueError as e:
                raise AppError(tr("Respuesta no válida de {url}", url=url)) from e

    def download(self, url: str, dest: Path, host: str | None) -> None:
        with self._open(url, host) as r, dest.open("wb") as out:
            size = 0
            try:
                while chunk := r.read(1 << 20):
                    size += len(chunk)
                    if size > MAX_BYTES:
                        raise AppError(tr("La descarga supera {mb} MB", mb=MAX_BYTES // 1024 // 1024))
                    out.write(chunk)
            except (OSError, http.client.HTTPException) as e:
                raise _net_error(url, e) from e


@dataclass(frozen=True)
class Download:
    url: str
    name: str
    digest: str | None  # "sha256:<hex>"


def default_cache() -> Path:
    return Path.home() / ".tv-opt" / "cache" / "apps"


def latest(app: App, http: Http) -> Download:
    """La versión más nueva de la app. En GitHub exige una huella sha256 publicada: sin ella no se instala."""
    src = app.source
    if isinstance(src, UrlSource):
        return Download(src.url, f"{app.id}.apk", None)
    release = http.json(f"https://api.github.com/repos/{src.repo}/releases/tags/{src.tag}")
    assets = cast("dict[str, Any]", release).get("assets") if isinstance(release, dict) else None
    best: tuple[int, dict[str, Any]] | None = None
    for a in cast("list[Any]", assets) if isinstance(assets, list) else []:
        if not isinstance(a, dict):
            continue
        a = cast("dict[str, Any]", a)
        m = re.search(src.asset, str(a.get("name")))
        if m and (best is None or int(m.group(1)) > best[0]):
            best = (int(m.group(1)), a)
    if best is None:
        raise AppError(tr("{app}: no hay ningún archivo que encaje en la versión «{tag}»", app=app.id, tag=src.tag))
    a = best[1]
    name, url, digest = str(a["name"]), str(a.get("browser_download_url")), a.get("digest")
    if Path(name).name != name or name in ("", ".", ".."):
        raise AppError(tr("{app}: nombre de archivo no válido: {name}", app=app.id, name=name))
    if not url.startswith(f"https://github.com/{src.repo}/releases/download/"):
        raise AppError(tr("{app}: la descarga no está en el repositorio {repo}", app=app.id, repo=src.repo))
    if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise AppError(tr("{app}: la versión no publica huella sha256; no se instala", app=app.id))
    return Download(url, name, digest)


def verify(app: App, path: Path) -> None:
    """AppError si el paquete o algún firmante no es el fijado en el catálogo."""
    try:
        package, certs = package_name(path), cert_digests(path)
    except ApkError as e:
        raise AppError(tr("{app}: no es un APK válido y firmado ({e})", app=app.id, e=e)) from e
    if package != app.package:
        raise AppError(tr("{app}: el paquete es «{got}», no «{want}»", app=app.id, got=package, want=app.package))
    bad = sorted(c for c in certs if c != app.cert_sha256) or ([] if certs else ["-"])
    if bad:
        raise AppError(tr("{app}: firma no fijada en el catálogo ({cert})", app=app.id, cert=", ".join(bad)))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(app: App, cache: Path, http: Http) -> Path:
    """Descarga la última versión a la caché y la deja ahí solo si pasa la huella y verify()."""
    dl = latest(app, http)
    folder = cache / app.id
    final, part = folder / dl.name, folder / f"{dl.name}.part"
    if dl.digest and final.is_file() and dl.digest == f"sha256:{_sha256(final)}":
        try:
            verify(app, final)
            return final
        except AppError:
            pass  # caché estropeada: se baja otra vez
    folder.mkdir(parents=True, exist_ok=True)
    host = app.source.host if isinstance(app.source, UrlSource) else None
    try:
        http.download(dl.url, part, host)
        if part.stat().st_size > MAX_BYTES:
            raise AppError(tr("{app}: la descarga supera {mb} MB", app=app.id, mb=MAX_BYTES // 1024 // 1024))
        if dl.digest and dl.digest != f"sha256:{_sha256(part)}":
            raise AppError(tr("{app}: la huella sha256 de la descarga no coincide con la publicada", app=app.id))
        verify(app, part)
        part.replace(final)
    except BaseException:
        part.unlink(missing_ok=True)
        raise
    return final


def run(
    profile_id: str, ids: list[str], serial: str, log: Log, http: Http | None = None, cache: Path | None = None
) -> int:
    """Instala o actualiza las apps (las de ids, o las de apps.conf), con el inicio delante.

    0 bien; 1 fallo (red, APK que no cuadra con el catálogo, tele); 2 perfil o catálogo inválido; 3 otra tele.
    """
    try:
        folder = engine.profile_dir(profile_id)
        if not folder.is_dir():
            raise Fail(2, tr("No existe el perfil: {path}", path=folder))
        env = load_env(folder)
        catalog = load_catalog()
        if ids:
            unknown = [i for i in ids if i not in catalog]
            if unknown:
                raise ProfileError(tr("App desconocida: {app}", app=", ".join(unknown)))
            wanted = [catalog[i] for i in dict.fromkeys(ids)]
        else:
            wanted = load_wanted(folder, catalog)  # antes de conectar: un perfil inválido no llega a la tele
        asks_house = not ids and bool(known(profile_id))  # sin carpeta de aparato no hay respuestas que mirar
        if not wanted and not asks_house:
            log.ok(tr("Este perfil no pide ninguna app"))
            return 0
        try:
            adb = Adb(serial, warn=log.warn, info=log.info)
        except ValueError as e:
            raise Fail(2, str(e)) from e
        engine.connect(adb, log)
        engine.check_device(adb, env, log)
        if asks_house:
            wanted = chosen(wanted, engine.device_of(adb, folder, log).answers, catalog)
        if not wanted:
            log.ok(tr("Este perfil no pide ninguna app"))
            return 0
        downloads = http or UrllibHttp()
        files = {app.package: fetch(app, cache or default_cache(), downloads) for app in wanted}
        homes = tuple({device.LAUNCHER, device.current_home(adb)} - {""})
        device.install(adb, files, set(), log, homes=homes)
    except Fail as e:
        log.error(str(e))
        return e.code
    except ProfileError as e:
        log.error(str(e))
        return e.exit_code
    except (AppError, AdbError) as e:
        log.error(str(e))
        return 1
    return 0
