"""run.py launcher: los APK (ya compilados o hechos aquí), instalar lo que cambia y el tema."""

from __future__ import annotations

import argparse
import os

from tvopt.commands import Subparsers, names, profile_option
from tvopt.core import current
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.core.profile import PROFILE_ID_RE, ROOT, ProfileError, load_env, profiles_dir

SHARED_LAUNCHER = ROOT / "launcher"  # parches, complementos y fondos comunes a todas las teles


def add(sub: Subparsers) -> None:
    parser = sub.add_parser(
        "launcher", help=tr("instala el launcher (ya compilado, o compilándolo aquí), los complementos y el tema")
    )
    profile_option(parser)
    parser.add_argument(
        *names("--solo-compilar", "--build-only"),
        dest="solo_compilar",
        action="store_true",
        help=tr("compila sin tocar la tele"),
    )
    parser.add_argument(
        *names("--forzar", "--force"),
        dest="forzar",
        action="store_true",
        help=tr("recompila y reinstala aunque no haya cambios"),
    )
    parser.add_argument(
        *names("--quitar", "--remove"),
        dest="quitar",
        action="store_true",
        help=tr("desinstala el inicio limpio y sus complementos, con el inicio de serie ya de vuelta"),
    )
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from pathlib import Path

    from tvopt.features.apps import UrllibHttp
    from tvopt.features.launcher import device, prebuilt, source, theme
    from tvopt.platforms.android import engine, memory
    from tvopt.platforms.android.adb import Adb, AdbError

    profile_id: str = args.perfil
    log = Log()
    try:
        if not PROFILE_ID_RE.match(profile_id):
            raise Fail(2, tr("Nombre de perfil inválido: {profile}", profile=profile_id))
        launcher_dir = profiles_dir() / profile_id / "launcher"
        stock = theme.stock_home(launcher_dir)  # valida config.json antes de compilar
        src = source.Source.load(SHARED_LAUNCHER)
        cyt = Path(os.environ.get("CYT_DIR") or ROOT.parent / "cleanyourtv")
        cache = source.default_cache()
        if args.solo_compilar:
            source.apks(src, cyt, profile_id, log, cache, force=args.forzar)
            log.ok(tr("Compilado (sin instalar)"))
            return 0
        serial = current.serial()
        if not serial:
            raise Fail(2, tr("Define TV_SERIAL (ip:puerto)"))
        adb = Adb(serial, warn=log.warn, info=log.info)
        adb.connect()
        engine.check_device(adb, load_env(launcher_dir.parent), log)  # con dos teles, el perfil puede ser el de la otra
        device_folder = engine.device_of(adb, launcher_dir.parent, log)
        if args.quitar:
            device.remove(adb, [device.LAUNCHER, *(pkg for _name, pkg in src.addons)], log)
            return 0
        device_folder.must_have_answers()
        answers = device_folder.answers
        if answers.clean_home is False:
            raise Fail(2, tr("En esta tele se eligió conservar el inicio de serie (run.py choose --clean-home yes)"))
        src = src.with_household(device_folder.path / "launcher" / "patches")
        ready = prebuilt.load(SHARED_LAUNCHER, src)
        if ready and prebuilt.fits(adb, ready, [device.LAUNCHER, *(pkg for _name, pkg in src.addons)]):
            apks = prebuilt.fetch(ready, cache.root, UrllibHttp(), log)
        else:
            if ready:
                log.info(tr("El launcher de esta tele lleva otra firma: se compila aquí con la de este ordenador"))
            apks = source.apks(src, cyt, profile_id, log, cache, force=args.forzar)
        wanted = {pkg: apks[name] for name, pkg in src.addons}
        wanted[device.LAUNCHER] = apks["launcher"]
        homes = (device.LAUNCHER, stock) if stock else (device.LAUNCHER,)
        device.install(adb, wanted, {pkg for _name, pkg in src.addons}, log, force=args.forzar, homes=homes)
        removed = engine.select(engine.load_wants(launcher_dir.parent, "debloat"), False, answers).pkgs
        config_file = theme.household(
            launcher_dir, answers.launcher, device_folder.path / "launcher" / "config.json", removed
        )
        theme.apply(adb, launcher_dir, log, force=args.forzar, shared=SHARED_LAUNCHER, config_file=config_file)
        config = theme.config(launcher_dir)
        if config.get("restore_key_services") is True:
            device.keep_alive(adb, log)
        if config.get("casa_row") or config.get("casa_service"):
            device.allow_dns_guard(adb, log)
        if device.REMOTE_ACCESS in wanted:
            device.allow_remote_access(adb, log)
        memory.save(adb, device_folder, log)
        log.ok(tr("Launcher, complementos y tema del perfil {profile} al día", profile=profile_id))
        return 0
    except Fail as e:
        log.error(str(e))
        return e.code
    except ProfileError as e:
        log.error(str(e))
        return e.exit_code
    except AdbError as e:
        log.error(str(e))
        return 1
