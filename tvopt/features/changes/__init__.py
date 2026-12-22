"""Los tipos de cambio que aplica el motor, en su orden dentro del plan (al deshacer, al revés)."""

from __future__ import annotations

from tvopt.core.contracts import ChangeKind
from tvopt.features.changes.appops import AppOps
from tvopt.features.changes.packages import Packages
from tvopt.features.changes.props import Props
from tvopt.features.changes.settings import Settings

KINDS: tuple[ChangeKind, ...] = (Packages(), Settings(), AppOps(), Props())
BY_NAME = {kind.name: kind for kind in KINDS}
