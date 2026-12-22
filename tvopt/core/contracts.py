"""Los contratos de la herramienta: qué tiene que dar un sistema de tele y qué un tipo de cambio.

Añadir un sistema: un módulo en tvopt/platforms/ y su línea en el registro. Añadir algo que cambiar en la tele: un
módulo en tvopt/features/changes/ y su línea en KINDS. El motor no cambia en ninguno de los dos casos.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from typing import Protocol

UNSET = "__UNSET__"  # el valor previo de algo que no estaba definido


def _table() -> dict[str, str]:
    return {}


@dataclass(frozen=True)
class Platform:
    """Un sistema de tele: cómo se llama, qué se puede hacer en él y qué necesita el ordenador."""

    id: str
    name: str
    guide: str  # docs/guides/<guide>.md, con los pasos para abrir la depuración
    requires: tuple[str, ...]  # claves de tvopt/setup/deps.py
    engine: bool  # quitar paquetes, ajustes, medir y deshacer
    clean_home: str  # «launcher» (run.py launcher), «sideload» (free-my-tv, a mano) o «» si no se puede


@dataclass(frozen=True)
class Snap:
    """Cómo está la tele: lo que lee la foto."""

    states: Mapping[str, str] = field(default_factory=_table)  # paquete → enabled, disabled o uninstalled
    settings: Mapping[str, str] = field(default_factory=_table)  # «ns clave» → valor
    ops: Mapping[str, str] = field(default_factory=_table)  # «paquete OP» → modo
    props: Mapping[str, str] = field(default_factory=_table)


@dataclass(frozen=True)
class Change:
    line: str  # su línea de plan.txt, que empieza por el nombre del tipo
    forward: str  # la orden que lo aplica en la tele
    undo: str


@dataclass(frozen=True)
class Verdict:
    """Lo que hay en la tele tras aplicar o deshacer una línea, frente a lo que tenía que haber."""

    got: str
    applied: str
    original: str


Fields = tuple[str, str, str, str, str]


class ChangeKind(Protocol):
    """Un tipo de cambio reversible: sabe qué falta, cómo se hace, cómo se deshace y cómo se comprueba."""

    name: str

    def changes(self, wanted: Mapping[str, str], snap: Snap, skip: Callable[[str], None]) -> Iterator[Change]:
        """Lo que hay que cambiar, en el orden de wanted; skip recibe lo que esta tele no tiene."""
        ...

    def verdict(self, line: Fields, snap: Snap) -> Verdict: ...

    def describe(self, line: Fields) -> str: ...
