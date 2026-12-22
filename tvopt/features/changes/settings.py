"""Ajustes de Android, también los botones del mando: «set <ns> <clave> <valor> <valor previo>»."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping

from tvopt.core.contracts import UNSET, Change, Fields, Snap, Verdict
from tvopt.core.i18n import tr

_SQ = "'\\''"  # comilla simple escapada para sh


class Settings:
    name = "set"

    def changes(self, wanted: Mapping[str, str], snap: Snap, skip: Callable[[str], None]) -> Iterator[Change]:
        for name, value in wanted.items():
            prev = snap.settings.get(name, UNSET)
            if prev == value:
                continue
            if prev == UNSET:
                undo = f"tvopt_run settings delete {name}"
            else:
                undo = f"tvopt_run settings put {name} '{prev.replace(chr(39), _SQ)}'"
            put = f"tvopt_run settings put {name} '{value}'" if value != UNSET else f"tvopt_run settings delete {name}"
            yield Change(f"set {name} {value} {prev}", put, undo)

    def verdict(self, line: Fields, snap: Snap) -> Verdict:
        _kind, ns, key, value, before = line
        return Verdict(snap.settings.get(f"{ns} {key}", UNSET), value, before)

    def describe(self, line: Fields) -> str:
        _kind, ns, key, value, before = line
        prev = tr("(sin definir)") + before[len(UNSET) :] if before.startswith(UNSET) else before
        return f"  settings  {ns} {key}: {prev} -> {tr('(sin definir)') if value == UNSET else value}"
