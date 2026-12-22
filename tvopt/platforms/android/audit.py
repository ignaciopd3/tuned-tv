"""Auditoría de solo lectura: diagnóstico Wi-Fi, rutas de APK e informe audit.md, como lib/audit.sh."""

from __future__ import annotations

import re
import stat
from pathlib import Path

from tvopt.core.i18n import tr
from tvopt.core.log import Log
from tvopt.platforms.android.adb import Adb, AdbError

WIFI = (
    'echo "## cmd wifi status"; cmd wifi status 2>&1; echo "## cmd wifi get-country-code"; '
    'cmd wifi get-country-code 2>&1; echo "## dumpsys wifi"; dumpsys wifi 2>&1'
)
_PROP_RE = re.compile(r"^\[([^\]]+)\]: \[(.*)\]$")
_READ_ONLY = stat.S_IREAD | stat.S_IRGRP | stat.S_IROTH


def _count(path: Path) -> int:
    return len(path.read_text(encoding="utf-8").splitlines())


def report(run_dir: Path, profile_name: str, match_prop: str) -> str:
    """El informe Markdown a partir de before/ y audit/, igual que el del motor de Bash."""
    before = run_dir / "before"
    props: dict[str, str] = {}
    for line in (before / "props.txt").read_text(encoding="utf-8").splitlines():
        match = _PROP_RE.match(line)
        if match:
            props[match.group(1)] = match.group(2)

    def p(key: str) -> str:
        return props.get(key) or "-"

    cc = "-"
    wifi = run_dir / "audit" / "wifi.txt"
    if wifi.is_file():
        lines = wifi.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if line.startswith("## cmd wifi get-country-code"):
                cc = (lines[i + 1] if i + 1 < len(lines) else "") or "-"
                break
    n_all, n_inst = _count(before / "packages.all"), _count(before / "packages.installed")
    n_disabled, n_system = _count(before / "packages.disabled"), _count(before / "packages.system")
    n_third = _count(before / "packages.third")
    android = " / ".join(p(f"ro.build.version.{k}") for k in ("release", "sdk", "security_patch"))
    country = (
        f"wificountrycode={p('ro.boot.wificountrycode')} · persist.sys.country={p('persist.sys.country')}"
        f" · locale={p('ro.product.locale')}"
    )
    return tr(
        """# Auditoría · {profile} · run {run}

| Campo | Valor |
|---|---|
| Marca / modelo | {brand} / {model} |
| {match_prop} | {match_value} |
| Chip | {chip} (plataforma {platform}) |
| Producto / dispositivo | {product} / {device} |
| Android / SDK / parche | {android} |
| Build | {fingerprint} |
| ABI | {abi} |
| País (props) | {country} |
| Country code Wi-Fi (cmd wifi) | {cc} |

## Paquetes

| Instalados | Deshabilitados | Desinstalados (usuario 0) | Sistema | Terceros |
|---|---|---|---|---|
| {installed} | {disabled} | {uninstalled} | {system} | {third} |

Ficheros: `before/` (estado completo, solo lectura) · `audit/wifi.txt` · `audit/packages.paths` (APK de cada paquete)
""",
        profile=profile_name,
        run=run_dir.name,
        brand=p("ro.product.brand"),
        model=p("ro.product.model"),
        match_prop=match_prop,
        match_value=p(match_prop),
        chip=p("ro.hardware.version_id"),
        platform=p("ro.board.platform"),
        product=p("ro.product.name"),
        device=p("ro.product.device"),
        android=android,
        fingerprint=p("ro.build.fingerprint"),
        abi=p("ro.product.cpu.abilist"),
        country=country,
        cc=cc,
        installed=n_inst,
        disabled=n_disabled,
        uninstalled=n_all - n_inst,
        system=n_system,
        third=n_third,
    )


def run(adb: Adb, run_dir: Path, profile_name: str, match_prop: str, log: Log) -> None:
    """Requiere run_dir/before (la foto ya tomada)."""
    audit_dir = run_dir / "audit"
    audit_dir.mkdir(parents=True, exist_ok=True)
    try:
        wifi = adb.shell(WIFI)
    except AdbError:
        wifi = ""
        log.warn(tr("Diagnóstico Wi-Fi incompleto (audit/wifi.txt)"))
    (audit_dir / "wifi.txt").write_text(wifi, encoding="utf-8", newline="\n")
    try:
        paths = adb.shell("pm list packages -f -u")
    except AdbError:
        paths = ""
        log.warn(tr("No se pudieron leer las rutas de APK"))
    lines = [line.removeprefix("package:") for line in paths.splitlines()]
    (audit_dir / "packages.paths").write_text("".join(f"{line}\n" for line in lines), encoding="utf-8", newline="\n")
    (run_dir / "audit.md").write_text(report(run_dir, profile_name, match_prop), encoding="utf-8", newline="\n")
    for path in (*audit_dir.iterdir(), run_dir / "audit.md"):
        path.chmod(_READ_ONLY)
    log.ok(tr("Auditoría: {path}", path=run_dir / "audit.md"))
