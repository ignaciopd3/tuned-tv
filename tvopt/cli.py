"""Órdenes de tv-opt (run.py)."""

from __future__ import annotations

import argparse
import io
import os
import sys
from pathlib import Path

from tvopt import __version__
from tvopt.adb.client import Adb, AdbError
from tvopt.android_tv import perf
from tvopt.commands import adb as adb_passthrough
from tvopt.commands import choose, detect, scan, setup, stock_home
from tvopt.core import current
from tvopt.core.answers import LEVELS
from tvopt.core.i18n import language, localize_argparse, tr
from tvopt.core.profile import PROFILE_ID_RE, ProfileError, load_env, profiles_dir

ROOT = Path(__file__).resolve().parent.parent
SHARED_LAUNCHER = ROOT / "launcher"  # parches, complementos y fondos comunes a todas las teles


def motor(args: list[str]) -> int:
    """El motor de Android TV y Fire OS (tvopt/android_tv/engine.py): foto, auditoría, plan, aplicar y deshacer."""
    from tvopt.android_tv import engine  # solo se carga cuando hace falta

    return engine.main(args)


def medir(profile_id: str, serial: str | None) -> int:
    """Mide el rendimiento de la tele sin tocar nada, guarda el informe y lo compara con la medida anterior."""
    from tvopt.android_tv import engine
    from tvopt.core.log import Fail, Log

    if not PROFILE_ID_RE.match(profile_id):
        print(tr("Nombre de perfil inválido: {profile}", profile=profile_id), file=sys.stderr)
        return 2
    profile_dir = profiles_dir() / profile_id
    try:
        env = load_env(profile_dir)
    except ProfileError as e:
        print(e, file=sys.stderr)
        return e.exit_code
    serial = current.serial(serial)
    if not serial:
        print(tr("Indica la tele con --serial <ip:puerto> o la variable TV_SERIAL"), file=sys.stderr)
        return 2
    try:
        adb = Adb(serial)
        adb.connect()
        got = adb.shell(f"getprop {env['MATCH_PROP']}").strip()
        if got != env["MATCH_VALUE"]:
            print(
                tr(
                    "La tele no coincide con el perfil: {prop}='{got}' (esperado '{want}')",
                    prop=env["MATCH_PROP"],
                    got=got,
                    want=env["MATCH_VALUE"],
                ),
                file=sys.stderr,
            )
            return 3
        out_dir = engine.device_of(adb, profile_dir, Log()).backups / "medidas"
        report = perf.measure(adb)
    except Fail as e:
        print(e, file=sys.stderr)
        return e.code
    except (AdbError, ValueError) as e:
        print(e, file=sys.stderr)
        return 1
    previous = sorted(out_dir.glob("*.json"))
    saved, markdown = perf.save(report, out_dir, env.get("PROFILE_NAME", profile_id))
    print(markdown)
    if previous:
        before = perf.from_json(previous[-1].read_text(encoding="utf-8"))
        print(tr("Comparado con la medida anterior ({stamp}):", stamp=previous[-1].stem))
        for line in perf.compare(before, report):
            print(f"  {line}")
    print("\n" + tr("Guardado en {path}", path=saved))
    return 0


def resultados(profile_id: str, device_id: str | None) -> int:
    """Antes y después de los cambios, con las medidas guardadas; escribe profiles/<tele>/results.md (en inglés)."""
    from tvopt.android_tv import results
    from tvopt.core import device

    if not PROFILE_ID_RE.match(profile_id):
        print(tr("Nombre de perfil inválido: {profile}", profile=profile_id), file=sys.stderr)
        return 2
    profile_dir = profiles_dir() / profile_id
    try:
        env = load_env(profile_dir)
        devices = [d for d in device.known(profile_id) if device_id in (None, d.id)]
        if len(devices) > 1:
            ids = ", ".join(d.id for d in devices)
            print(tr("Hay varias teles de este modelo: elige una con --device ({ids})", ids=ids), file=sys.stderr)
            return 2
        if device_id and not devices:
            print(tr("No conozco la tele {device} de este perfil", device=device_id), file=sys.stderr)
            return 2
        found = results.compute(devices[0].backups if devices else profile_dir / "backups")
    except ProfileError as e:
        print(e, file=sys.stderr)
        return e.exit_code
    except results.NoResults as e:
        print(e, file=sys.stderr)
        return 1
    name = env.get("PROFILE_NAME", profile_id)
    out = profile_dir / "results.md"
    out.write_text(results.to_markdown(found, name, english=True), encoding="utf-8", newline="\n")
    print(results.to_markdown(found, name, english=language() == "en"))
    print(tr("Guardado en {path}", path=out))
    return 0


def launcher(profile_id: str, build_only: bool, force: bool) -> int:
    """El launcher del perfil: APK (de la caché si no cambian los parches), instalación de lo que cambia y tema."""
    from tvopt.android_tv import engine
    from tvopt.android_tv.launcher import device, source, theme
    from tvopt.core.log import Fail, Log

    log = Log()
    try:
        if not PROFILE_ID_RE.match(profile_id):
            raise Fail(2, tr("Nombre de perfil inválido: {profile}", profile=profile_id))
        launcher_dir = profiles_dir() / profile_id / "launcher"
        stock = theme.stock_home(launcher_dir)  # valida config.json antes de compilar
        src = source.Source.load(SHARED_LAUNCHER)
        cyt = Path(os.environ.get("CYT_DIR") or ROOT.parent / "cleanyourtv")
        apks = source.apks(src, cyt, profile_id, log, source.default_cache(), force=force)
        if build_only:
            log.ok(tr("Compilado (sin instalar)"))
            return 0
        serial = current.serial()
        if not serial:
            raise Fail(2, tr("Define TV_SERIAL (ip:puerto)"))
        adb = Adb(serial, warn=log.warn, info=log.info)
        adb.connect()
        device_folder = engine.device_of(adb, launcher_dir.parent, log)
        answers = device_folder.answers
        if answers.clean_home is False:
            raise Fail(2, tr("En esta tele se eligió conservar el inicio de serie (run.py choose --clean-home yes)"))
        wanted = {pkg: apks[name] for name, pkg in src.addons}
        wanted[device.LAUNCHER] = apks["launcher"]
        homes = (device.LAUNCHER, stock) if stock else (device.LAUNCHER,)
        device.install(adb, wanted, {pkg for _name, pkg in src.addons}, log, force=force, homes=homes)
        config_file = theme.household(launcher_dir, answers.launcher, device_folder.path / "launcher" / "config.json")
        theme.apply(adb, launcher_dir, cyt, log, force=force, shared=SHARED_LAUNCHER, config_file=config_file)
        config = theme.config(launcher_dir)
        if config.get("restore_key_services") is True:
            device.keep_alive(adb, log)
        if config.get("casa_row") or config.get("casa_service"):
            device.allow_dns_guard(adb, log)
        if device.REMOTE_ACCESS in wanted:
            device.allow_remote_access(adb, log)
        log.ok(tr("Launcher, complementos y tema del perfil {profile} al día", profile=profile_id))
        return 0
    except Fail as e:
        log.error(str(e))
        return e.code
    except AdbError as e:
        log.error(str(e))
        return 1


def casa(action: str, serial: str | None) -> int:
    """Casa con Home Assistant: conectar, proponer los papeles, enviarlos a la tele y probar el aviso del timbre."""
    from getpass import getpass

    from tvopt.integrations.casa import ha

    try:
        if action in ("conectar", "connect"):
            config = ha.load()
            url = input(tr("Dirección de Home Assistant (p. ej. http://192.168.1.10:8123): ")).strip()
            token = getpass(tr("Token de larga duración (no se ve al escribirlo): ")).strip()
            api = ha.HaApi(url or str(config.get("url", "")), token)
            version = api.version()
            config.update({"url": api.url, "token": token})
            print(tr("Conectado a Home Assistant {version}; guardado en {path}", version=version, path=ha.save(config)))
            return 0
        if action in ("descubrir", "discover"):
            config = ha.load()
            if not config.get("url") or not config.get("token"):
                raise ha.HaError(tr("Falta conectar con Home Assistant: run.py casa conectar"))
            states = ha.HaApi(str(config["url"]), str(config["token"])).states()
            proposal = ha.propose(states)
            if config.get("roles") or config.get("timbres"):
                target = ha.save(proposal, ha.config_path().with_name("ha.propuesta.json"))
                print(
                    tr(
                        "Ya tenías papeles: la propuesta va aparte, en {path}; pasa a ha.json lo que quieras",
                        path=target,
                    )
                )
            else:
                config.update(proposal)
                print(tr("Propuesta guardada en {path}:", path=ha.save(config)))
            for line in ha.describe(proposal, states):
                print(line)
            print(tr("Revísala antes de enviarla: quita lo que no quieras y mira qué abre cada timbre"))
            return 0
        serial = current.serial(serial)
        if not serial:
            print(tr("Indica la tele con --serial <ip:puerto> o la variable TV_SERIAL"), file=sys.stderr)
            return 2
        adb = Adb(serial)
        adb.connect()
        if action in ("enviar", "send"):
            got = ha.push(adb, ha.load())
            linked = (
                tr("conectada") if got["linked"] else tr("aún sin conectar (la tele tiene que llegar a la dirección)")
            )
            print(
                tr(
                    "Casa tiene la configuración ({doorbells} timbres); Home Assistant: {linked}",
                    doorbells=got["doorbells"],
                    linked=linked,
                )
            )
        else:
            ha.simulate(adb, "timbre")
            print(tr("Timbre simulado en la tele: debería salir el aviso (Atrás lo cierra)"))
        return 0
    except (ha.HaError, AdbError) as e:
        print(e, file=sys.stderr)
        return 1


def apps(profile_id: str, ids: list[str], serial: str | None) -> int:
    """Instala o actualiza las apps del perfil (o las ids dadas), verificadas y con el inicio delante."""
    from tvopt.android_tv import apps as app_installer
    from tvopt.core.log import Log

    log = Log()
    serial = current.serial(serial)
    if not serial:
        log.error(tr("Indica la tele con --serial <ip:puerto> o la variable TV_SERIAL"))
        return 2
    return app_installer.run(profile_id, ids, serial, log)


def comprobar(profile_id: str, include_caution: bool, serial: str | None, level: str, as_json: bool) -> int:
    """Lista ✓/✗ de lo que el perfil pide y la tele aún no tiene; solo lee. 0 si no hay ✗."""
    from tvopt.android_tv import check
    from tvopt.core.log import Log

    log = Log(quiet=as_json)
    serial = current.serial(serial)
    if not serial:
        log.error(tr("Indica la tele con --serial <ip:puerto> o la variable TV_SERIAL"))
        return 2
    return check.run(profile_id, serial, include_caution, log, level=level, as_json=as_json)


def _names(spanish: str, english: str) -> tuple[str, str]:
    """Las dos formas de una opción valen siempre; la ayuda enseña primero la del idioma de quien la lee."""
    return (english, spanish) if language() == "en" else (spanish, english)


def build_parser() -> argparse.ArgumentParser:
    localize_argparse()
    parser = argparse.ArgumentParser(prog="run.py", description=tr("tv-opt: conectar, limpiar y optimizar teles"))
    parser.add_argument("--version", action="version", version=f"tv-opt {__version__}")
    sub = parser.add_subparsers(dest="orden", required=True, metavar=tr("orden"))
    for command in (setup, scan, detect, choose, stock_home):
        command.add(sub)
    sub.add_parser("adb", help=tr("adb sobre la tele actual (adb shell …)"))
    sub.add_parser(
        "motor", aliases=["engine"], help=tr("el motor: foto, auditoría, plan, aplicar y deshacer (motor --help)")
    )
    measure = sub.add_parser("medir", aliases=["measure"], help=tr("mide el rendimiento de la tele sin tocar nada"))
    measure.add_argument(
        *_names("--perfil", "--profile"),
        dest="perfil",
        metavar=tr("PERFIL"),
        default=current.profile(),
        help=tr("perfil de la tele (carpeta de profiles/)"),
    )
    measure.add_argument("--serial", help=tr("ip:puerto de la tele (por defecto, la variable TV_SERIAL)"))
    res = sub.add_parser(
        "resultados",
        aliases=["results"],
        help=tr("compara las medidas de antes y de después de los cambios y escribe results.md para compartir"),
    )
    res.add_argument(
        *_names("--perfil", "--profile"),
        dest="perfil",
        metavar=tr("PERFIL"),
        default=current.profile(),
        help=tr("perfil de la tele (carpeta de profiles/)"),
    )
    res.add_argument("--device", metavar="ID", help=tr("cuál, si hay varias teles del mismo modelo"))
    lch = sub.add_parser("launcher", help=tr("compila (con caché) e instala el launcher, los complementos y el tema"))
    lch.add_argument(
        *_names("--perfil", "--profile"),
        dest="perfil",
        metavar=tr("PERFIL"),
        default=current.profile(),
        help=tr("perfil de la tele (carpeta de profiles/)"),
    )
    lch.add_argument(
        *_names("--solo-compilar", "--build-only"),
        dest="solo_compilar",
        action="store_true",
        help=tr("compila sin tocar la tele"),
    )
    lch.add_argument(
        *_names("--forzar", "--force"),
        dest="forzar",
        action="store_true",
        help=tr("recompila y reinstala aunque no haya cambios"),
    )
    app = sub.add_parser(
        "apps", help=tr("instala o actualiza las apps del perfil, verificadas, sin tocar lo que ya tiene la tele")
    )
    app.add_argument(
        *_names("--perfil", "--profile"),
        dest="perfil",
        metavar=tr("PERFIL"),
        default=current.profile(),
        help=tr("perfil de la tele (carpeta de profiles/)"),
    )
    app.add_argument("ids", nargs="*", metavar="ID", help=tr("apps a instalar (por defecto, las de apps.conf)"))
    app.add_argument("--serial", help=tr("ip:puerto de la tele (por defecto, la variable TV_SERIAL)"))
    chk = sub.add_parser(
        "comprobar",
        aliases=["check"],
        help=tr("comprueba qué le falta a la tele de lo que pide el perfil, sin tocar nada"),
    )
    chk.add_argument(
        *_names("--perfil", "--profile"),
        dest="perfil",
        metavar=tr("PERFIL"),
        default=current.profile(),
        help=tr("perfil de la tele (carpeta de profiles/)"),
    )
    chk.add_argument(
        *_names("--incluir-opcionales", "--include-caution"),
        dest="incluir_opcionales",
        action="store_true",
        help=tr("también lo opcional (packages.caution)"),
    )
    chk.add_argument("--serial", help=tr("ip:puerto de la tele (por defecto, la variable TV_SERIAL)"))
    chk.add_argument("--level", choices=LEVELS, default="", help=tr("cuánto se limpia"))
    chk.add_argument("--json", action="store_true", help=tr("salida corta en JSON"))
    home = sub.add_parser(
        "casa", aliases=["home"], help=tr("Casa con Home Assistant: conectar, descubrir, enviar y probar el timbre")
    )
    home.add_argument(
        "accion",
        metavar=tr("ACCIÓN"),
        choices=["conectar", "descubrir", "enviar", "probar", "connect", "discover", "send", "test"],
        help=tr("conectar, descubrir, enviar o probar"),
    )
    home.add_argument("--serial", help=tr("ip:puerto de la tele (por defecto, la variable TV_SERIAL)"))
    return parser


def _utf8_output() -> None:
    # La consola de Windows usa cp1252 por defecto y estropea los acentos y el «·» de los informes.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    _utf8_output()
    args = sys.argv[1:] if argv is None else argv
    if args[:1] in (["motor"], ["engine"]):
        # Todo lo que sigue es del motor, también --help: argparse no debe interpretarlo.
        return motor(args[1:])
    if args[:1] == ["adb"]:
        return adb_passthrough.run(args[1:])
    parsed = build_parser().parse_args(args)
    if hasattr(parsed, "run"):
        return parsed.run(parsed)
    if parsed.orden in ("medir", "measure"):
        return medir(parsed.perfil, parsed.serial)
    if parsed.orden in ("resultados", "results"):
        return resultados(parsed.perfil, parsed.device)
    if parsed.orden == "launcher":
        return launcher(parsed.perfil, parsed.solo_compilar, parsed.forzar)
    if parsed.orden == "apps":
        return apps(parsed.perfil, parsed.ids, parsed.serial)
    if parsed.orden in ("comprobar", "check"):
        return comprobar(parsed.perfil, parsed.incluir_opcionales, parsed.serial, parsed.level, parsed.json)
    if parsed.orden in ("casa", "home"):
        return casa(parsed.accion, parsed.serial)
    return 2
