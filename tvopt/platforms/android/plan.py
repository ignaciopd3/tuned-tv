"""Plan de cambios (perfil frente a tele) y los scripts que lo aplican y lo deshacen, como lib/apply.sh."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

from tvopt.core.contracts import Fields, Snap
from tvopt.core.i18n import tr
from tvopt.features.changes import BY_NAME, KINDS

REMOTE_HELPER = 'tvopt_run() { if o=$("$@" 2>&1); then echo "OK $*"; else echo "FAIL $* :: $o"; fi; }'
# Android escribe los permisos (appops) con retraso: sin esto, un reinicio a los pocos minutos los pierde.
SAVE_APPOPS = "cmd appops write-settings >/dev/null 2>&1 || true"


@dataclass(frozen=True)
class Plan:
    """lines es plan.txt: «pkg <paquete> <método> <estado previo>» y «set <ns> <clave> <valor> <valor previo>»."""

    lines: tuple[str, ...]
    forward: tuple[str, ...]
    undo: tuple[str, ...]  # ya en orden inverso


def build(wanted: Mapping[str, Mapping[str, str]], snap: Snap, skip: Callable[[str], None]) -> Plan:
    """Lo que hay que cambiar para que la tele (snap) quede como pide el perfil: wanted[tipo][nombre] = valor."""
    changes = [c for kind in KINDS for c in kind.changes(wanted.get(kind.name, {}), snap, skip)]
    return Plan(
        tuple(c.line for c in changes), tuple(c.forward for c in changes), tuple(c.undo for c in reversed(changes))
    )


def remote_script(commands: tuple[str, ...]) -> str:
    """Script sh para la tele: cada línea informa OK/FAIL con tvopt_run (no «r»: en mksh es un alias de fc)."""
    save = (SAVE_APPOPS,) if any("cmd appops set " in c for c in commands) else ()
    return "".join(f"{line}\n" for line in (REMOTE_HELPER, *commands, *save))


def write(p: Plan, run_dir: Path) -> None:
    """plan.txt, apply.remote.sh y rollback.remote.sh, con saltos de línea de Unix (los lee el sh de la tele)."""
    (run_dir / "plan.txt").write_text("".join(f"{line}\n" for line in p.lines), encoding="utf-8", newline="\n")
    (run_dir / "apply.remote.sh").write_text(remote_script(p.forward), encoding="utf-8", newline="\n")
    (run_dir / "rollback.remote.sh").write_text(remote_script(p.undo), encoding="utf-8", newline="\n")


def fields(line: str) -> Fields:
    """Los cinco campos de una línea de plan.txt; el último es el resto (un valor previo puede llevar espacios)."""
    parts = line.split(maxsplit=4)
    parts += [""] * (5 - len(parts))
    return parts[0], parts[1], parts[2], parts[3], parts[4].rstrip()


def describe(lines: tuple[str, ...]) -> str:
    """El plan legible, como plan_print del motor de Bash; vacío si no hay cambios."""
    if not lines:
        return ""
    out = ["\n" + tr("Plan: {count} cambios", count=len(lines))]
    for line in map(fields, lines):
        if line[0] in BY_NAME:  # check enseña tal cual las líneas que aquí no salgan
            out.append(BY_NAME[line[0]].describe(line))
    return "\n".join(out) + "\n\n"
