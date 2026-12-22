"""El plan completo de cada perfil sobre una tele de fábrica, fijado en tests/golden/: un refactor no puede cambiarlo.

Si cambias un perfil a propósito: TVOPT_UPDATE_GOLDEN=1 uv run pytest tests/test_golden_plans.py, y revisa el diff.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from tvopt.android_tv import engine, plan

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "tests" / "golden"
PROFILES = sorted(p for p in (ROOT / "profiles").iterdir() if p.is_dir() and not p.name.startswith(("_", ".")))


def _plan(profile: Path) -> str:
    """Todo lo del perfil instalado y activo, y ningún ajuste definido: sale cada cambio que el perfil sabe hacer."""
    w = engine.load_wants(profile, "all", include_caution=True)
    pkgs = {*w.pkgs, *(op.split(" ")[0] for op in w.ops)}
    p = plan.build(
        w.pkgs,
        w.sets,
        w.set_order,
        dict.fromkeys(pkgs, "enabled"),
        {},
        lambda _text: None,
        w.ops,
        w.op_order,
        dict.fromkeys(w.ops, "default"),
        w.props,
        w.prop_order,
        {},
    )
    return "\n".join([*p.lines, "", "# apply", *p.forward, "", "# undo", *p.undo, ""])


@pytest.mark.parametrize("profile", PROFILES, ids=[p.name for p in PROFILES])
def test_the_plan_of_each_profile_does_not_change(profile: Path) -> None:
    golden = GOLDEN / f"{profile.name}.txt"
    got = _plan(profile)
    if os.environ.get("TVOPT_UPDATE_GOLDEN"):
        golden.write_text(got, encoding="utf-8", newline="\n")
    if not golden.is_file():
        pytest.skip("perfil nuevo, sin plan fijado todavía")
    assert got == golden.read_text(encoding="utf-8")
