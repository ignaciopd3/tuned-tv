"""run.py results: antes y después de los cambios; escribe profiles/<tele>/results.md (en inglés)."""

from __future__ import annotations

import argparse
import sys

from tvopt.commands import Subparsers, profile_option
from tvopt.core import device
from tvopt.core.i18n import language, tr
from tvopt.core.profile import PROFILE_ID_RE, ProfileError, load_env, profiles_dir


def add(sub: Subparsers) -> None:
    parser = sub.add_parser(
        "resultados",
        aliases=["results"],
        help=tr("compara las medidas de antes y de después de los cambios y escribe results.md para compartir"),
    )
    profile_option(parser)
    parser.add_argument("--device", metavar="ID", help=tr("cuál, si hay varias teles del mismo modelo"))
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from tvopt.platforms.android import results

    profile_id: str = args.perfil
    device_id: str | None = args.device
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
