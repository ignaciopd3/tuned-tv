"""Paquetes: «pkg <paquete> <método> <estado previo>»."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping

from tvopt.core.contracts import Change, Fields, Snap, Verdict
from tvopt.core.i18n import tr


class Packages:
    name = "pkg"

    def changes(self, wanted: Mapping[str, str], snap: Snap, skip: Callable[[str], None]) -> Iterator[Change]:
        for pkg in sorted(wanted):
            want, cur = wanted[pkg], snap.states.get(pkg, "absent")
            if cur == "absent":
                skip(tr("{pkg} no está en esta TV; se omite", pkg=pkg))
            elif want == "disable" and cur == "enabled":
                yield Change(
                    f"pkg {pkg} disable {cur}",
                    f"tvopt_run pm disable-user --user 0 {pkg}",
                    f"tvopt_run pm enable --user 0 {pkg}",
                )
            elif want == "uninstall" and cur in ("enabled", "disabled"):
                restore = f"tvopt_run cmd package install-existing --user 0 {pkg}"
                yield Change(
                    f"pkg {pkg} uninstall {cur}",
                    f"tvopt_run pm uninstall -k --user 0 {pkg}",
                    f"{restore}; tvopt_run pm disable-user --user 0 {pkg}" if cur == "disabled" else restore,
                )

    def verdict(self, line: Fields, snap: Snap) -> Verdict:
        _kind, pkg, method, before, _rest = line
        return Verdict(snap.states.get(pkg, "absent"), "disabled" if method == "disable" else "uninstalled", before)

    def describe(self, line: Fields) -> str:
        return f"  {line[2]:<9} {line[1]:<50} " + tr("(ahora: {state})", state=line[3])
