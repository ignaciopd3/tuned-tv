"""run.py measure: mide sin tocar nada, guarda el informe y lo compara con el anterior."""

from __future__ import annotations

import argparse
import sys

from tvopt.commands import Subparsers, profile_option, serial_option
from tvopt.core import current
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log
from tvopt.core.profile import PROFILE_ID_RE, ProfileError, load_env, profiles_dir


def add(sub: Subparsers) -> None:
    parser = sub.add_parser("medir", aliases=["measure"], help=tr("mide el rendimiento de la tele sin tocar nada"))
    profile_option(parser)
    serial_option(parser)
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.platforms.android import engine, perf
    from tvopt.platforms.android.adb import Adb, AdbError

    profile_id: str = args.perfil
    if not PROFILE_ID_RE.match(profile_id):
        print(tr("Nombre de perfil inválido: {profile}", profile=profile_id), file=sys.stderr)
        return 2
    profile_dir = profiles_dir() / profile_id
    try:
        env = load_env(profile_dir)
    except ProfileError as e:
        print(e, file=sys.stderr)
        return e.exit_code
    serial = current.serial(args.serial)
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
