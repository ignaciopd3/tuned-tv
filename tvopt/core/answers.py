"""Lo que eligió la casa para una tele (answers.json en la carpeta del aparato): el perfil no se edita para nadie.

Todo es opcional; sin respuestas, manda el perfil. run.py choose lo escribe y el motor, el launcher, las apps y check
lo leen.
"""

from __future__ import annotations

import json
import re
from collections.abc import Container, Iterable, Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, cast

from tvopt.core.i18n import tr
from tvopt.core.manifests import COSTS, PKG_RE
from tvopt.core.profile import ProfileError

LEVELS = ("safe", "moderate", "aggressive")
PRIVACY = ("microphone", "location", "ads", "usage")  # lo que la casa quiere apagado; lo apaga quien la prepara
ASKED = "form.txt"  # en la carpeta del aparato: qué hay que decidir en esta tele (run.py form)
_HOST_RE = re.compile(r"^(?=.{1,253}$)[a-z0-9-]+(\.[a-z0-9-]+)+$", re.IGNORECASE)


def _no_launcher() -> dict[str, Any]:
    return {}


@dataclass(frozen=True)
class Answers:
    level: str | None = None  # None: lo de siempre (packages.remove, y lo opcional con --include-caution)
    clean_home: bool | None = None
    dns: bool | str | None = None  # False: sin DNS privado; un nombre: ese en vez del del perfil
    keep: tuple[str, ...] = ()  # paquetes, o un coste entero (voice, cast…)
    apps: tuple[str, ...] | None = None  # ids del catálogo, en vez de apps.conf
    privacy: tuple[str, ...] | None = None  # de PRIVACY
    launcher: dict[str, Any] = field(default_factory=_no_launcher)  # claves de config.json que cambian en esta casa

    @property
    def dock(self) -> tuple[str, ...]:
        return tuple(self.launcher.get("dock_apps", ()))


def _bad(name: str) -> ProfileError:
    return ProfileError(tr("answers.json: valor inválido en {field}", field=name))


def _strings(data: Mapping[str, Any], name: str) -> tuple[str, ...]:
    value = cast("object", data.get(name) or [])
    if not isinstance(value, list):
        raise _bad(name)
    items = cast("list[object]", value)
    if not all(isinstance(v, str) for v in items):
        raise _bad(name)
    return tuple(str(v) for v in items)


def parse(data: object) -> Answers:
    """Las respuestas, validadas; ProfileError si algo no cuadra o sobra."""
    if not isinstance(data, dict):
        raise _bad("json")
    values = cast("dict[str, Any]", data)
    unknown = sorted(set(values) - set(Answers.__dataclass_fields__))
    if unknown:
        raise _bad(unknown[0])
    level, home, dns, launcher = (values.get(k) for k in ("level", "clean_home", "dns", "launcher"))
    if level is not None and level not in LEVELS:
        raise _bad("level")
    if home is not None and not isinstance(home, bool):
        raise _bad("clean_home")
    if dns is not None and not isinstance(dns, bool) and not (isinstance(dns, str) and _HOST_RE.match(dns)):
        raise _bad("dns")
    if launcher is not None and not isinstance(launcher, dict):
        raise _bad("launcher")
    overrides = cast("dict[str, Any]", launcher or {})
    for key in ("dock_apps", "hidden_apps"):
        if not all(PKG_RE.match(p) for p in _strings(overrides, key)):
            raise _bad(key)
    keep = _strings(values, "keep")
    if not all(k in COSTS or PKG_RE.match(k) for k in keep):
        raise _bad("keep")
    apps = None if values.get("apps") is None else _strings(values, "apps")
    privacy = None if values.get("privacy") is None else _strings(values, "privacy")
    if not set(privacy or ()) <= set(PRIVACY):
        raise _bad("privacy")
    return Answers(level, home, dns, keep, apps, privacy, overrides)


def missing(asked: Iterable[str], chosen: Answers, named: Container[str]) -> list[str]:
    """Lo que pregunta esta tele y nadie ha contestado. Lo que no viene a cuento con lo elegido no falta."""
    beside = {"dock": chosen.clean_home is not False, "keep": chosen.level == "aggressive"}
    return [name for name in asked if name not in named and beside.get(name, True)]


def load(path: Path) -> Answers:
    if not path.is_file():
        return Answers()
    try:
        return parse(json.loads(path.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as e:
        raise ProfileError(tr("No se pudo leer {path}: {e}", path=path, e=e)) from e


def to_dict(answers: Answers) -> dict[str, Any]:
    """Solo lo contestado. «Ninguna app» y «nada que apagar» también son respuestas."""
    data = asdict(answers)
    lists = {name: list(getattr(answers, name) or ()) for name in ("keep", "apps", "privacy")}
    return {k: lists.get(k, v) for k, v in data.items() if v is not None and (v or k not in ("keep", "launcher"))}


def save(path: Path, answers: Answers) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(to_dict(answers), ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")
