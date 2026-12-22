"""Paquetes: «pkg <paquete> <método> <estado previo>». «enable» lo devuelve, también si se desinstaló."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping

from tvopt.core.contracts import Change, Fields, Snap, Verdict
from tvopt.core.i18n import tr

_AFTER = {"disable": "disabled", "uninstall": "uninstalled", "enable": "enabled"}


class Packages:
    name = "pkg"

    def changes(self, wanted: Mapping[str, str], snap: Snap, skip: Callable[[str], None]) -> Iterator[Change]:
        for pkg in sorted(wanted):
            want, cur = wanted[pkg], snap.states.get(pkg, "absent")
            if want == "enable":
                yield from self._back(pkg, cur)
            elif cur == "absent":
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

    def _back(self, pkg: str, cur: str) -> Iterator[Change]:
        enable = f"tvopt_run pm enable --user 0 {pkg}"
        if cur == "disabled":
            yield Change(f"pkg {pkg} enable {cur}", enable, f"tvopt_run pm disable-user --user 0 {pkg}")
        elif cur == "uninstalled":
            yield Change(
                f"pkg {pkg} enable {cur}",
                f"tvopt_run cmd package install-existing --user 0 {pkg}; {enable}",
                f"tvopt_run pm uninstall -k --user 0 {pkg}",
            )

    def verdict(self, line: Fields, snap: Snap) -> Verdict:
        _kind, pkg, method, before, _rest = line
        return Verdict(snap.states.get(pkg, "absent"), _AFTER[method], before)

    def describe(self, line: Fields) -> str:
        return f"  {line[2]:<9} {line[1]:<50} " + tr("(ahora: {state})", state=line[3])
