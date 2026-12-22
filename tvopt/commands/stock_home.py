"""run.py stock-home off|on: quitar el inicio de serie (con el limpio ya instalado) o recuperarlo."""

from __future__ import annotations

import argparse

from tvopt.commands import Subparsers
from tvopt.core import current
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.core.profile import ProfileError, load_env, profile_file, profiles_dir
from tvopt.platforms.android.adb import Adb, AdbError


def add(sub: Subparsers) -> None:
    text = tr("off: Home pasa al inicio limpio; on: vuelve al de serie")
    parser = sub.add_parser("stock-home", help=text)
    parser.add_argument("state", choices=("off", "on"), help=text)
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.features import stock_home
    from tvopt.features.launcher import theme
    from tvopt.platforms.android import engine, memory

    log = Log()
    try:
        pdir = profiles_dir() / current.profile()
        if not current.serial() or not current.profile():
            raise Fail(2, tr("No hay tele actual con perfil: ejecuta run.py detect"))
        env = load_env(pdir)
        if profile_file(pdir, "launcher/config.json").is_file() and theme.stock_home(pdir / "launcher"):
            log.ok(tr("Fire OS: el inicio de serie se redirige"))
            return 0
        adb = Adb(current.serial(), warn=log.warn, info=log.info)
        engine.connect(adb, log)
        engine.check_device(adb, env, log)
        device = engine.device_of(adb, pdir, log)
        (stock_home.off if args.state == "off" else stock_home.on)(adb, device.path / "stock_home.txt", log)
        memory.save(adb, device, log)
    except (Fail, ProfileError, AdbError, ValueError) as e:
        log.error(str(e))
        return e.code if isinstance(e, Fail) else 2 if isinstance(e, ProfileError) else 1
    return 0
