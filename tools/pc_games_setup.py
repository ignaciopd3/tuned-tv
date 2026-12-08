#!/usr/bin/env python3
"""Baja de su sitio oficial lo que hay que instalar para jugar a los juegos del PC en la tele.

Sunshine para el PC y Moonlight para cada aparato: siempre la última versión que publica cada proyecto en GitHub,
comprobada con la huella (SHA-256) que GitHub da de cada archivo. En el repo no se guarda ningún instalador. Con
--install, además instala Moonlight por ADB en una tele Android, con el inicio delante.

Uso: USAGE, más abajo.
"""
import hashlib
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # para tvopt al lanzarlo como script
from tvopt.core.i18n import N_, tr  # noqa: E402

USAGE = """Uso:  python tools/pc_games_setup.py [--install] sunshine | android | webos | tizen | windows | all
  sunshine: Sunshine para el PC de los juegos (instalador de Windows).
  android:  Moonlight para Android TV, Google TV y Fire TV. Con --install y TV_SERIAL (ip:puerto), lo instala por ADB.
  webos:    Moonlight TV para teles LG.
  tizen:    Moonlight para teles Samsung de 2020 en adelante.
  windows:  Moonlight para otro PC con Windows.
  all:      todos.
Se pueden pedir varios. Los archivos quedan en .tv-opt/pc-games dentro de tu carpeta personal.
"""
MOONLIGHT = "com.limelight"
# qué → proyecto de GitHub, patrón del archivo de su última versión, y qué hacer con él
PROGRAMS = {
    "sunshine": (
        "LizardByte/Sunshine",
        r"^Sunshine-Windows-AMD64-installer\.msi$",
        N_("Ábrelo en el PC de los juegos para instalarlo (pide permiso de administrador)"),
    ),
    "android": (
        "moonlight-stream/moonlight-android",
        r"^app-nonRoot-release\.apk$",
        N_("Para instalarlo en la tele: repite con --install y TV_SERIAL (ip:puerto)"),
    ),
    "webos": (
        "mariotaku/moonlight-tv",
        r"_arm\.ipk$",
        N_("Se instala con el modo desarrollador de LG: docs/guides/pc-games.es.md"),
    ),
    "tizen": (
        "brightcraft/moonlight-tizen",
        r"^Moonlight\.wgt$",
        N_("Se instala con el modo desarrollador de Samsung: docs/guides/pc-games.es.md"),
    ),
    "windows": (
        "moonlight-stream/moonlight-qt",
        r"^MoonlightSetup-.*\.exe$",
        N_("Ábrelo en el otro PC para instalarlo"),
    ),
}


def pick(release: dict, pattern: str) -> dict | None:
    """El archivo de una versión de GitHub cuyo nombre encaja con el patrón."""
    return next((a for a in release.get("assets", []) if re.search(pattern, a["name"])), None)


def target(dest: Path, repo: str, release: dict, asset: dict) -> Path:
    """Dónde se guarda: proyecto, versión y la extensión del archivo."""
    return dest / f"{repo.split('/')[1]}-{release['tag_name']}{Path(asset['name']).suffix}"


def matches(path: Path, digest: str) -> bool:
    """El archivo tiene la huella que publica GitHub («sha256:…»)."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return digest == f"sha256:{h.hexdigest()}"


def latest(repo: str) -> dict:
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=30) as r:
            return json.load(r)
    except OSError as e:
        sys.exit(tr("GitHub no respondió para {repo}: {detail}", repo=repo, detail=e))


def get(kind: str, dest: Path) -> Path:
    """Deja en dest la última versión de un programa y devuelve su ruta. Sin huella correcta no queda nada."""
    repo, pattern, _hint = PROGRAMS[kind]
    release = latest(repo)
    asset = pick(release, pattern)
    url = asset["browser_download_url"] if asset else ""
    if not asset or not str(asset.get("digest", "")).startswith("sha256:") or not url.startswith("https://github.com/"):
        sys.exit(tr("{repo} no publica ahora un archivo con huella que encaje con {pattern}", repo=repo, pattern=pattern))
    path = target(dest, repo, release, asset)
    if path.is_file() and matches(path, asset["digest"]):
        print(tr("{kind}: ya estaba, {path}", kind=kind, path=path))
        return path
    part = path.with_name(path.name + ".part")
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(request, timeout=60) as r, part.open("wb") as f:
            for block in iter(lambda: r.read(1 << 20), b""):
                f.write(block)
    except OSError as e:
        part.unlink(missing_ok=True)
        sys.exit(tr("GitHub no respondió para {repo}: {detail}", repo=repo, detail=e))
    if not matches(part, asset["digest"]):
        part.unlink()
        sys.exit(tr("La huella de {name} no es la que publica GitHub: no se guarda", name=asset["name"]))
    part.replace(path)
    print(tr("{kind}: bajado y comprobado, {path}", kind=kind, path=path))
    return path


def install_android(apk: Path) -> None:
    """Moonlight a la tele por ADB: solo si no tiene ya ese mismo APK, y solo con el inicio delante."""
    from tvopt.adb.client import Adb
    from tvopt.android_tv.launcher import device
    from tvopt.core.log import Log

    serial = os.environ.get("TV_SERIAL") or sys.exit(tr("Indica la tele con la variable TV_SERIAL (ip:puerto)"))
    adb = Adb(serial)
    adb.connect()
    home = adb.shell("cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME | tail -1").split("/")[0]
    device.install(adb, {MOONLIGHT: apk}, set(), Log(), homes=tuple({device.LAUNCHER, home.strip()} - {""}))


def main() -> None:
    args = sys.argv[1:]
    install = "--install" in args
    kinds = [a for a in args if a != "--install"]
    if "all" in kinds:
        kinds = list(PROGRAMS)
    if not kinds or any(k not in PROGRAMS for k in kinds):
        sys.exit(tr(USAGE))
    dest = Path.home() / ".tv-opt" / "pc-games"
    dest.mkdir(parents=True, exist_ok=True)
    for kind in dict.fromkeys(kinds):
        path = get(kind, dest)
        if install and kind == "android":
            install_android(path)
        else:
            print("  " + tr(PROGRAMS[kind][2]))


if __name__ == "__main__":
    from tvopt.adb.client import AdbError
    from tvopt.core.log import Fail

    try:
        main()
    except (AdbError, Fail, ValueError) as e:
        sys.exit(str(e))
