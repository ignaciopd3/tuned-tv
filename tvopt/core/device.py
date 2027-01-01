"""La carpeta de cada aparato, fuera del repo: ~/.tv-opt/devices/<perfil>-<huella>/ (o TVOPT_HOME).

Un perfil describe un modelo; lo de una tele concreta (copias para deshacer, medidas y respuestas de la casa) va aquí.
Dos teles del mismo modelo no comparten nunca sus copias. La huella sale del número de serie, que no se guarda.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from tvopt.core import answers
from tvopt.core.answers import Answers
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log

SERIAL_PROPS = ("ro.serialno", "ro.boot.serialno")
_PROP_RE = re.compile(r"^\[([^\]]+)\]: \[(.+)\]$")
_RUN_GLOB = "2*"  # las ejecuciones del motor se llaman por su fecha


def home() -> Path:
    return Path(os.environ.get("TVOPT_HOME") or Path.home() / ".tv-opt")


def fingerprint(props: Mapping[str, str], fallback: str = "") -> str:
    """La huella del aparato por su número de serie; sin él, por fallback (su dirección). «» si no hay nada."""
    for name in SERIAL_PROPS:
        value = props.get(name, "").strip()
        if value and value.lower() != "unknown":
            return hashlib.sha256(value.encode()).hexdigest()[:10]
    return hashlib.sha256(f"addr:{fallback}".encode()).hexdigest()[:10] if fallback else ""


@dataclass(frozen=True)
class Device:
    profile_id: str
    id: str

    @property
    def path(self) -> Path:
        return home() / "devices" / f"{self.profile_id}-{self.id}"

    @property
    def answers(self) -> Answers:
        return answers.load(self.path / "answers.json")

    def must_have_answers(self) -> None:
        """Nada se aplica a una tele sin saber qué quiere quien la usa."""
        if not (self.path / "answers.json").is_file():
            raise Fail(2, tr("Nadie ha dicho qué quiere en esta tele: pregúntalo (run.py form) y guárdalo (choose)"))

    @property
    def backups(self) -> Path:
        return self.path / "backups"


def known(profile_id: str) -> list[Device]:
    """Los aparatos de este perfil que ya tienen carpeta en este ordenador."""
    pattern = re.compile(re.escape(profile_id) + r"-([0-9a-f]{10})")
    folder = home() / "devices"
    names = sorted(p.name for p in folder.iterdir() if p.is_dir()) if folder.is_dir() else []
    return [Device(profile_id, m.group(1)) for m in map(pattern.fullmatch, names) if m]


def _run_owner(run: Path) -> str:
    """La huella de la tele de una ejecución antigua, por la foto que guardó; «» si no se puede saber."""
    try:
        lines = (run / "before" / "props.txt").read_text(encoding="utf-8").splitlines()
    except OSError:
        return ""
    return fingerprint({m.group(1): m.group(2) for m in map(_PROP_RE.match, lines) if m})


def adopt_legacy(device: Device, legacy: Path, log: Log) -> None:
    """Copia a la carpeta del aparato lo que quedó en profiles/<tele>/backups; el original no se toca.

    Solo las ejecuciones de esta tele. Las medidas no dicen de qué tele son: se copian si todo lo demás es de esta.
    """
    if device.backups.exists() or not legacy.is_dir():
        return
    runs = sorted(d for d in legacy.glob(_RUN_GLOB) if d.is_dir())
    owners = {run: _run_owner(run) for run in runs}
    mine = [run for run in runs if owners[run] == device.id]
    alone = len(mine) == len(runs)
    if runs and not mine:
        log.warn(tr("{path} tiene copias de otra tele del mismo modelo: no se usan con esta", path=legacy))
        return
    partial = device.path / "backups.partial"  # si la copia se corta, no queda una carpeta a medias que parezca buena
    if partial.exists():
        raise Fail(1, tr("Quedó una copia a medias en {path}: revísala y bórrala antes de seguir", path=partial))
    partial.mkdir(parents=True)
    for run in mine:
        shutil.copytree(run, partial / run.name)
    original = legacy / "ORIGINAL"
    if alone:
        for extra in legacy.iterdir():
            if extra in owners:
                continue
            if extra.is_dir():
                shutil.copytree(extra, partial / extra.name)
            else:
                shutil.copy2(extra, partial / extra.name)
    else:
        log.warn(tr("{path} mezcla teles del mismo modelo: se copian solo las ejecuciones de esta", path=legacy))
        marked = original.read_text(encoding="utf-8").strip() if original.is_file() else ""
        first = marked if marked in {run.name for run in mine} else mine[0].name
        (partial / "ORIGINAL").write_text(first + "\n", encoding="utf-8", newline="\n")
    partial.rename(device.backups)
    log.ok(tr("Copias de esta tele llevadas a {path} (las antiguas siguen en su sitio)", path=device.backups))
