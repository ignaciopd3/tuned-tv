"""run.py choose: guarda lo que ha elegido la casa para la tele actual."""

from __future__ import annotations

import argparse
from dataclasses import replace

from tvopt.commands import Subparsers
from tvopt.core import answers, current
from tvopt.core.i18n import tr
from tvopt.core.log import Log
from tvopt.core.manifests import COSTS
from tvopt.core.output import emit
from tvopt.core.profile import ProfileError


def add(sub: Subparsers) -> None:
    parser = sub.add_parser("choose", help=tr("guarda lo elegido para la tele actual (lo que no se nombra, no cambia)"))
    parser.add_argument("--level", choices=answers.LEVELS, help=tr("cuánto se limpia"))
    parser.add_argument("--clean-home", choices=("yes", "no"), help=tr("cambiar el inicio de serie por el limpio"))
    parser.add_argument("--dns", metavar="HOST", help=tr("yes (el del perfil), no (ninguno) o un servidor DNS privado"))
    keep_help = tr("lo que se queda: paquetes o {costs}", costs=", ".join(COSTS))
    parser.add_argument("--keep", nargs="*", metavar="X", help=keep_help)
    parser.add_argument("--apps", nargs="*", metavar="ID", help=tr("apps del catálogo que se instalan"))
    parser.add_argument("--dock", nargs="*", metavar="PKG", help=tr("apps del inicio, en orden"))
    parser.add_argument("--hide", nargs="*", metavar="PKG", help=tr("apps que van solo a la biblioteca"))
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    device = current.device()
    if device is None:
        Log().error(tr("No hay tele actual con perfil: ejecuta run.py detect"))
        return 2
    path = device.path / "answers.json"
    try:
        old = answers.load(path)
        launcher = dict(old.launcher)
        for key, value in (("dock_apps", args.dock), ("hidden_apps", args.hide)):
            if value is not None:
                launcher[key] = value
        new = replace(old, launcher=launcher)
        if args.level:
            new = replace(new, level=args.level)
        if args.clean_home:
            new = replace(new, clean_home=args.clean_home == "yes")
        if args.dns:
            new = replace(new, dns={"yes": True, "no": False}.get(args.dns, args.dns))
        if args.keep is not None:
            new = replace(new, keep=tuple(args.keep))
        if args.apps is not None:
            new = replace(new, apps=tuple(args.apps))
        # Por el mismo validador que la lectura: nunca se guarda algo que luego no se pueda leer.
        new = answers.parse({**answers.to_dict(new), "keep": list(new.keep), "apps": _list(new.apps)})
        answers.save(path, new)
    except ProfileError as e:
        Log().error(str(e))
        return e.exit_code
    emit(answers.to_dict(new))
    return 0


def _list(apps: tuple[str, ...] | None) -> list[str] | None:
    return None if apps is None else list(apps)
