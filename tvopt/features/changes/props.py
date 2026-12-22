"""Nivel del registro del sistema: «prop <propiedad> <valor> <valor previo>»."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping

from tvopt.core.contracts import UNSET, Change, Fields, Snap, Verdict
from tvopt.core.i18n import tr


class Props:
    name = "prop"

    def changes(self, wanted: Mapping[str, str], snap: Snap, skip: Callable[[str], None]) -> Iterator[Change]:
        for name, value in wanted.items():
            prev = snap.props.get(name, UNSET)
            if prev != value:
                undo = f"tvopt_run setprop {name} {prev}" if prev != UNSET else f"tvopt_run setprop {name} ''"
                yield Change(f"prop {name} {value} {prev}", f"tvopt_run setprop {name} {value}", undo)

    def verdict(self, line: Fields, snap: Snap) -> Verdict:
        _kind, name, value, before, _rest = line
        return Verdict(snap.props.get(name, UNSET), value, before)

    def describe(self, line: Fields) -> str:
        before = tr("(sin definir)") if line[3] == UNSET else line[3]
        return f"  {tr('propiedad'):<9} {line[1]}: {before} -> {line[2]}"
