"""run.py comprobar: lista ✓/✗ de lo que el perfil pide y la tele aún no tiene. Solo lee; no cambia nada.

Un ✗ es algo que falta (o que no se pudo leer: nunca un ✓ por no saber); «i» es información que no suspende.
"""

from __future__ import annotations

import os
import re
import shutil
import stat
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from tvopt.adb.client import Adb, AdbError
from tvopt.android_tv import apps, engine, plan, snapshot
from tvopt.android_tv.launcher import device, source, theme
from tvopt.core import output
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.core.profile import ProfileError, load_env

SHARED_LAUNCHER = engine.ROOT / "launcher"
_VERSION_RE = re.compile(r"versionCode=(\d+)")


@dataclass(frozen=True)
class Item:
    ok: bool | None  # None: solo información
    text: str


def profile_items(lines: tuple[str, ...]) -> list[Item]:
    """Paquetes, ajustes, permisos, registro y botones: un ✗ por cada cambio que el plan aún tendría que hacer."""
    if not lines:
        return [Item(True, tr("Paquetes, ajustes, permisos, registro y botones: como pide el perfil"))]
    rows = [row.strip() for row in plan.describe(lines).splitlines() if row.startswith("  ")]
    if len(rows) != len(lines):  # describe da una fila por línea; si no cuadra, las líneas del plan tal cual
        rows = list(lines)
    return [Item(False, re.sub(r"\s+", " ", row)) for row in rows]


def plan_items(
    wants: engine.Wants,
    states: dict[str, str],
    settings: dict[str, str],
    ops: dict[str, str],
    props: dict[str, str],
) -> list[Item]:
    """profile_items, sin dar por bueno lo que plan.build se salta por «no está»: si la lectura falló, es un ✗."""
    skipped: list[str] = []
    p = plan.build(
        wants.pkgs,
        wants.sets,
        wants.set_order,
        states,
        settings,
        skipped.append,
        wants.ops,
        wants.op_order,
        ops,
        wants.props,
        wants.prop_order,
        props,
    )
    items: list[Item] = []
    if "enabled" not in states.values():  # sin «pm list packages», todo leería «uninstalled» y daría un ✓ falso
        items.append(Item(False, tr("No se pudo leer la lista de paquetes de la tele")))
    for name in wants.op_order:
        pkg, op = name.split(" ", 1)
        if ops.get(name, "absent") == "absent" and states.get(pkg) in ("enabled", "disabled"):
            skipped.remove(tr("{pkg} no está en esta TV; se omite {op}", pkg=pkg, op=op))
            items.append(Item(False, tr("No se pudo leer el permiso {op} de {pkg}", pkg=pkg, op=op)))
    # El resto (un paquete que de verdad no está) no suspende, pero se ve en la salida.
    done = [
        i for i in profile_items(p.lines) if not (items and i.ok)
    ]  # sin el «✓ como pide el perfil» junto a un ✗ de lectura
    return [*done, *items, *(Item(None, w) for w in skipped)]


def _read(adb: Adb, packages: list[str], versions: bool = False) -> dict[str, tuple[bool, int | None]]:
    """(instalado, versionCode) de cada paquete, en una sola ida y vuelta. Un paquete que falta no es un error."""
    sections: dict[str, str] = {}
    for i, pkg in enumerate(packages):
        sections[f"p{i}"] = f"pm path {pkg} 2>/dev/null | head -1"
        if versions:
            sections[f"v{i}"] = f"dumpsys package {pkg} 2>/dev/null | grep -m1 versionCode="
    got = adb.batch(sections)
    found: dict[str, tuple[bool, int | None]] = {}
    for i, pkg in enumerate(packages):
        code = _VERSION_RE.search(got.get(f"v{i}", ""))
        found[pkg] = (got.get(f"p{i}", "").strip().startswith("package:"), int(code.group(1)) if code else None)
    return found


def _unreadable(e: AdbError) -> list[Item]:
    return [Item(False, tr("No se pudo leer la tele: {detail}", detail=e))]


def launcher_items(adb: Adb, profile_dir: Path, overrides: Mapping[str, object] | None = None) -> list[Item]:
    """El launcher limpio, que sea el inicio y sus complementos; solo si el perfil lo tiene (launcher/config.json)."""
    folder = profile_dir / "launcher"
    if not (folder / "config.json").is_file():
        return []
    stock = theme.stock_home(folder)
    addons = source.Source.load(SHARED_LAUNCHER).addons
    packages = [device.LAUNCHER, *(pkg for _name, pkg in addons)]
    try:
        installed = _read(adb, packages)
    except AdbError as e:
        return _unreadable(e)
    items: list[Item] = []
    for pkg in packages:
        name = tr("Launcher limpio") if pkg == device.LAUNCHER else tr("Complemento {pkg}", pkg=pkg)
        if installed[pkg][0]:
            items.append(Item(True, tr("{name}: instalado", name=name)))
        else:
            items.append(Item(False, tr("{name}: sin instalar (run.py launcher)", name=name)))
    if installed.get(device.REMOTE_ACCESS, (False, None))[0]:
        items += remote_access_items(adb, {**theme.config(folder), **(overrides or {})})
    if stock:
        items.append(Item(None, tr("Fire OS: el inicio de serie se redirige")))
    else:
        home = device.current_home(adb)
        if home == device.LAUNCHER:
            items.append(Item(True, tr("El inicio es el launcher limpio")))
        else:
            items.append(Item(False, tr("El inicio no es el launcher limpio (ahora: {home})", home=home or "?")))
    return items


def remote_access_items(adb: Adb, config: Mapping[str, object]) -> list[Item]:
    """Remote Access instalado no basta: sin WRITE_SECURE_SETTINGS sus dos OK solo abren Opciones para desarrolladores,
    y oculto en el inicio nadie lo encuentra delante de la tele."""
    perm = "android.permission.WRITE_SECURE_SETTINGS: granted=true"
    try:
        got = adb.batch({"g": f"dumpsys package {device.REMOTE_ACCESS} 2>/dev/null | grep -c '{perm}'"})
    except AdbError as e:
        return _unreadable(e)
    items: list[Item] = []
    if got.get("g", "").strip() not in ("", "0"):
        items.append(Item(True, tr("Remote Access: abre y cierra la depuración por red con dos OK")))
    else:
        items.append(Item(False, tr("Remote Access: sin permiso para abrir y cerrar la depuración (run.py launcher)")))
    hidden = config.get("hidden_apps")
    if isinstance(hidden, list) and device.REMOTE_ACCESS in hidden:
        items.append(Item(None, tr("Remote Access está oculto en el inicio (hidden_apps)")))
    return items


def apps_items(adb: Adb, wanted: list[apps.App], http: apps.Http | None) -> list[Item]:
    """Cada app del perfil, instalada o no; con red, un aviso si hay una versión más nueva (nunca un ✗ por la red)."""
    if not wanted:
        return []
    try:
        found = _read(adb, [a.package for a in wanted], versions=http is not None)
    except AdbError as e:
        return _unreadable(e)
    items: list[Item] = []
    for app in wanted:
        installed, version = found[app.package]
        if not installed:
            items.append(Item(False, tr("App {app}: sin instalar (run.py apps)", app=app.id)))
            continue
        items.append(Item(True, tr("App {app}: instalada", app=app.id)))
        if http is None or not isinstance(app.source, apps.GithubSource):
            continue  # un origen URL no publica números de versión que comparar
        try:
            newest = apps.latest(app, http)
            match = re.search(app.source.asset, newest.name)
            if not match or version is None:
                raise apps.AppError(tr("no se pudo leer el número de versión"))
        except apps.AppError as e:
            items.append(Item(None, tr("App {app}: no se pudo comprobar la última versión ({e})", app=app.id, e=e)))
            continue
        if int(match.group(1)) > version:
            items.append(
                Item(
                    None,
                    tr(
                        "App {app}: hay una versión más nueva: {new} (instalada: {old})",
                        app=app.id,
                        new=match.group(1),
                        old=version,
                    ),
                )
            )
    return items


def adb_item() -> Item:
    """ADB está abierto mientras se comprueba, por fuerza; se recuerda cerrarlo si así se decidió."""
    return Item(None, tr("ADB abierto: ciérralo al terminar si así se decidió"))


def render(items: list[Item]) -> str:
    return "".join(f"{'✓' if i.ok else ('i' if i.ok is None else '✗')} {i.text}\n" for i in items)


def _writable(func: object, path: str, _error: BaseException) -> None:
    # Las fotos quedan en solo lectura; en Windows eso impide borrarlas.
    os.chmod(path, stat.S_IWRITE)
    if os.path.isdir(path):
        os.rmdir(path)
    else:
        os.unlink(path)


def json_summary(items: list[Item]) -> dict[str, object]:
    return {
        "ok": not any(i.ok is False for i in items),
        "done": sum(i.ok is True for i in items),
        "missing": [i.text for i in items if i.ok is False],
        "info": [i.text for i in items if i.ok is None],
    }


def run(
    profile_id: str,
    serial: str,
    include_caution: bool,
    log: Log,
    http: apps.Http | None = None,
    level: str = "",
    as_json: bool = False,
) -> int:
    """0 si todo está como pide el perfil, 1 si falta algo o no se pudo leer; 2 perfil inválido; 3 otra tele."""
    try:
        pdir = engine.profile_dir(profile_id)
        if not pdir.is_dir():
            raise Fail(2, tr("No existe el perfil: {path}", path=pdir))
        env = load_env(pdir)
        everything = engine.load_wants(pdir, "all")
        catalog = apps.load_catalog()
        wanted = apps.load_wanted(pdir, catalog)
        try:
            adb = Adb(serial, warn=log.warn, info=log.info)
        except ValueError as e:
            raise Fail(2, str(e)) from e
        engine.connect(adb, log)
        engine.check_device(adb, env, log)
        device_folder = engine.device_of(adb, pdir, log)
        answers = device_folder.answers
        wants = engine.select(everything, include_caution, answers, level)
        wanted = apps.chosen(wanted, answers, catalog)
        engine.protect_active_keyboard(adb, wants.pkgs)
        tmp = Path(tempfile.mkdtemp(prefix="tvopt-comprobar-"))  # la foto solo sirve para comparar: no va a backups/
        try:
            before = tmp / "before"
            snapshot.take(adb, before, log, tuple(wants.op_order))
            states, settings = snapshot.load(before)
            items = plan_items(wants, states, settings, snapshot.load_appops(before), snapshot.load_props(before))
        finally:
            shutil.rmtree(tmp, onexc=_writable)
        items += [
            *([] if answers.clean_home is False else launcher_items(adb, pdir, answers.launcher)),
            *apps_items(adb, wanted, (http or apps.UrllibHttp()) if wanted else None),
            adb_item(),
        ]
    except Fail as e:
        log.error(str(e))
        return e.code
    except ProfileError as e:
        log.error(str(e))
        return e.exit_code
    except AdbError as e:
        log.error(str(e))
        return 1
    if as_json:
        output.emit(json_summary(items))
    else:
        print(render(items), end="", flush=True)
    return 1 if any(i.ok is False for i in items) else 0
