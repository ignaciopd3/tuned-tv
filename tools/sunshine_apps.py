#!/usr/bin/env python3
"""Genera el apps.json de Sunshine con una ficha por juego del PC, cada una con su carátula.

Encuentra solo los juegos de Steam (por sus bibliotecas) y los de Epic (por los manifiestos de su lanzador); los
demás se le dan en una lista. No toca Sunshine: deja apps.json y covers/ en una carpeta, y copiarlo a la
configuración de Sunshine (que pide permiso de administrador) es un paso aparte. Solo Windows.

Uso: USAGE, más abajo.
"""
import base64
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # para tvopt.core.i18n al lanzarlo como script
from tvopt.core.i18n import tr  # noqa: E402

USAGE = """Uso:  python tools/sunshine_apps.py [--extra juegos.json] [carpeta]
  carpeta: donde se dejan apps.json y covers/ (por defecto, .tv-opt/sunshine en tu carpeta personal).
  --extra juegos.json: juegos que no son de Steam ni de Epic. Una lista de objetos con «name», «exe» (la ruta
  entera al ejecutable) y, si quieres carátula, «steam» (el número del juego en la tienda de Steam).
"""
STEAM_ART = "https://shared.cloudflare.steamstatic.com/store_item_assets/steam/apps/{id}/library_600x900_2x.jpg"
EPIC_URI = "com.epicgames.launcher://apps/{ns}%3A{item}%3A{app}?action=launch&silent=true"
EPIC = Path(os.environ.get("ProgramData", r"C:\ProgramData")) / "Epic" / "EpicGamesLauncher" / "Data"
LAYERS = r"Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers"
NOT_GAMES = {228980}  # Steamworks Common Redistributables
# Sunshine solo admite carátulas PNG y las tiendas las dan en JPG: las convierte el propio Windows
TO_PNG = (
    "Add-Type -AssemblyName System.Drawing; Get-ChildItem -LiteralPath $env:COVERS -Filter *.jpg | ForEach-Object { "
    "$i = [System.Drawing.Image]::FromFile($_.FullName); "
    "$i.Save([IO.Path]::ChangeExtension($_.FullName, 'png'), [System.Drawing.Imaging.ImageFormat]::Png); "
    "$i.Dispose(); Remove-Item -LiteralPath $_.FullName }"
)


def steam_games(steam: Path) -> list[dict]:
    """Los juegos instalados en todas las bibliotecas de Steam: nombre y número."""
    index = steam / "steamapps" / "libraryfolders.vdf"
    if not index.is_file():
        return []
    paths = re.findall(r'"path"\s+"([^"]+)"', index.read_text("utf-8", "replace"))
    games = []
    for library in dict.fromkeys(Path(p.replace("\\\\", "\\")) for p in paths):
        for manifest in sorted((library / "steamapps").glob("appmanifest_*.acf")):
            text = manifest.read_text("utf-8", "replace")
            appid, name = re.search(r'"appid"\s+"(\d+)"', text), re.search(r'"name"\s+"([^"]*)"', text)
            if appid and name and int(appid[1]) not in NOT_GAMES:
                games.append({"name": name[1], "steam": int(appid[1])})
    return games


def epic_games(manifests: Path) -> list[dict]:
    """Los juegos instalados con el lanzador de Epic, sin contenidos adicionales ni instalaciones a medias."""
    games = []
    for path in sorted(manifests.glob("*.item")):
        m = json.loads(path.read_text("utf-8"))
        if m.get("bIsIncompleteInstall") or m.get("MainGameAppName", m["AppName"]) != m["AppName"]:
            continue
        games.append(
            {"name": m["DisplayName"], "epic": (m["CatalogNamespace"], m["CatalogItemId"], m["AppName"])}
        )
    return games


def epic_cover(catalog: Path, item_id: str) -> str | None:
    """URL de la carátula vertical de un juego de Epic, del catálogo que guarda su lanzador."""
    if not catalog.is_file():
        return None
    for item in json.loads(base64.b64decode(catalog.read_bytes())):
        if item.get("id") == item_id:
            images = {i["type"]: i["url"] for i in item.get("keyImages", [])}
            return images.get("DieselGameBoxTall") or images.get("DieselGameBox")
    return None


def needs_admin(exe: str) -> bool:
    """El ejecutable está marcado «ejecutar como administrador»: sin `elevated`, Sunshine falla con el error 740."""
    import winreg

    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(root, LAYERS) as key:
                if "RUNASADMIN" in winreg.QueryValueEx(key, exe)[0]:
                    return True
        except OSError:
            pass
    return False


def entry(game: dict, elevated: bool = False) -> dict:
    """La ficha de Sunshine de un juego: Steam y Epic por su dirección, los demás por su ejecutable."""
    app: dict = {"name": game["name"]}
    if "exe" in game:
        exe = Path(game["exe"])
        app["cmd"] = f'"{exe}"'
        app["working-dir"] = str(exe.parent)
        if elevated:
            app["elevated"] = True
    elif "epic" in game:
        ns, item, name = game["epic"]
        app["cmd"] = EPIC_URI.format(ns=ns, item=item, app=name)
    else:
        app["detached"] = [f"steam://rungameid/{game['steam']}"]
    return app


def slug(name: str) -> str:
    return "".join(c if c.isascii() and c.isalnum() else "-" for c in name.lower()).strip("-")


def fetch(url: str, dest: Path) -> bool:
    if not url.startswith("https://"):
        return False
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=30) as r:
            data = r.read()
    except OSError:
        return False
    if data[:3] != b"\xff\xd8\xff" and data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    dest.write_bytes(data)
    return True


def steam_root() -> Path | None:
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            return Path(winreg.QueryValueEx(key, "SteamPath")[0])
    except OSError:
        return None


def main() -> None:
    args = sys.argv[1:]
    extra: list[dict] = []
    if "--extra" in args:
        at = args.index("--extra")
        if at + 1 >= len(args):
            sys.exit(tr(USAGE))
        extra = json.loads(Path(args[at + 1]).read_text("utf-8"))
        del args[at : at + 2]
    if len(args) > 1 or any(a.startswith("-") for a in args):
        sys.exit(tr(USAGE))
    if sys.platform != "win32":
        sys.exit(tr("Solo funciona en Windows"))
    out = Path(args[0]) if args else Path.home() / ".tv-opt" / "sunshine"
    covers = out / "covers"
    covers.mkdir(parents=True, exist_ok=True)

    steam = steam_root()
    found = (steam_games(steam) if steam else []) + epic_games(EPIC / "Manifests") + extra
    games = sorted({g["name"]: g for g in found}.values(), key=lambda g: g["name"].lower())  # la lista manda
    apps: list[dict] = [{"name": "Desktop", "image-path": "desktop.png"}]
    if steam:
        apps.append(
            {
                "name": "Steam Big Picture",
                "cmd": "steam://open/bigpicture",
                "prep-cmd": [{"do": "", "undo": "steam://close/bigpicture"}],
                "auto-detach": True,
                "wait-all": True,
                "image-path": "steam.png",
            }
        )
    for game in games:
        if "exe" in game and not Path(game["exe"]).is_file():
            print(tr("{name}: no encuentro {exe}; se queda sin ficha", name=game["name"], exe=game["exe"]))
            continue
        app = entry(game, elevated="exe" in game and needs_admin(game["exe"]))
        png = covers / f"{slug(game['name'])}.png"
        if "steam" in game:
            url = STEAM_ART.format(id=game["steam"])
        else:
            url = epic_cover(EPIC / "Catalog" / "catcache.bin", game["epic"][1]) if "epic" in game else None
        if png.is_file() or (url and fetch(url, png.with_suffix(".jpg"))):
            app["image-path"] = str(png)
        else:
            print(tr("{name}: sin carátula", name=game["name"]))
        apps.append(app)
    subprocess.run(["powershell", "-NoProfile", "-Command", TO_PNG], env={**os.environ, "COVERS": str(covers)}, check=True)
    for app in apps:  # la carátula que no se pudo convertir no se anuncia
        if "covers" in app.get("image-path", "") and not Path(app["image-path"]).is_file():
            del app["image-path"]
    (out / "apps.json").write_text(json.dumps({"env": {}, "apps": apps}, indent=2, ensure_ascii=False), "utf-8")
    print(tr("{count} fichas en {path}", count=len(apps), path=out / "apps.json"))


if __name__ == "__main__":
    main()
