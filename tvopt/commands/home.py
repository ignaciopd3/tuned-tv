"""run.py casa: Casa con Home Assistant (conectar, proponer los papeles, enviarlos y probar el timbre)."""

from __future__ import annotations

import argparse
import sys

from tvopt.commands import Subparsers, serial_option
from tvopt.core import current
from tvopt.core.i18n import tr


def add(sub: Subparsers) -> None:
    parser = sub.add_parser(
        "casa", aliases=["home"], help=tr("Casa con Home Assistant: conectar, descubrir, enviar y probar el timbre")
    )
    parser.add_argument(
        "accion",
        metavar=tr("ACCIÓN"),
        choices=["conectar", "descubrir", "enviar", "probar", "connect", "discover", "send", "test"],
        help=tr("conectar, descubrir, enviar o probar"),
    )
    serial_option(parser)
    parser.set_defaults(run=run)


def run(args: argparse.Namespace) -> int:
    from getpass import getpass

    from tvopt.integrations.casa import ha
    from tvopt.platforms.android.adb import Adb, AdbError

    action: str = args.accion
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
        serial = current.serial(args.serial)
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
