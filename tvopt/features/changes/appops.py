"""Permisos por app (appops): «op <paquete> <OPERACIÓN> <modo> <modo previo>»."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping

from tvopt.core.contracts import Change, Fields, Snap, Verdict
from tvopt.core.i18n import tr


class AppOps:
    name = "op"

    def changes(self, wanted: Mapping[str, str], snap: Snap, skip: Callable[[str], None]) -> Iterator[Change]:
        for name, mode in wanted.items():
            pkg, op = name.split(" ", 1)
            prev = snap.ops.get(name, "absent")
            if prev == "absent":
                skip(tr("{pkg} no está en esta TV; se omite {op}", pkg=pkg, op=op))
            elif prev != mode:
                yield Change(
                    f"op {name} {mode} {prev}",
                    f"tvopt_run cmd appops set {name} {mode}",
                    f"tvopt_run cmd appops set {name} {prev}",
                )

    def verdict(self, line: Fields, snap: Snap) -> Verdict:
        _kind, pkg, op, mode, before = line
        return Verdict(snap.ops.get(f"{pkg} {op}", "absent"), mode, before)

    def describe(self, line: Fields) -> str:
        return f"  appops    {line[1]} {line[2]}: {line[4]} -> {line[3]}"
