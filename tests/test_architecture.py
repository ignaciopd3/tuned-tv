"""La estructura se cumple: quién puede importar a quién, y que las guías y las skills no apunten a algo que no está."""

from __future__ import annotations

import argparse
import ast
import re
from pathlib import Path

import pytest

from tvopt.cli import build_parser
from tvopt.platforms import PLATFORMS

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted((ROOT / ".claude" / "skills").rglob("*.md"))
DOCS = [*SKILLS, *ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md")]
# Cada capa y lo único de tvopt que puede importar.
LAYERS = {
    "core": ("tvopt.core",),
    "features/changes": ("tvopt.core", "tvopt.features.changes"),
    "platforms/__init__.py": ("tvopt.core",),
    "platforms/android/adb.py": ("tvopt.core",),
    "setup": ("tvopt.core", "tvopt.setup"),
}


def _imports(path: Path) -> set[str]:
    """Los módulos de tvopt que importa, también dentro de una función."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            found |= {f"{node.module}.{alias.name}" for alias in node.names}
    return {name for name in found if name.startswith("tvopt")}


def _files(layer: str) -> list[Path]:
    path = ROOT / "tvopt" / layer
    return [path] if path.is_file() else sorted(path.rglob("*.py"))


@pytest.mark.parametrize("layer", LAYERS)
def test_each_layer_only_knows_the_ones_below(layer: str) -> None:
    files = _files(layer)
    assert files
    wrong = [
        f"{path.relative_to(ROOT).as_posix()} importa {name}"
        for path in files
        for name in sorted(_imports(path))
        if not name.startswith(LAYERS[layer])
    ]
    assert not wrong


def test_only_the_cli_knows_the_commands() -> None:
    for path in sorted((ROOT / "tvopt").rglob("*.py")):
        if path.name != "cli.py" and path.parent.name != "commands":
            assert not [n for n in _imports(path) if n.startswith(("tvopt.commands", "tvopt.cli"))], path


def test_every_system_has_its_guide_in_both_languages() -> None:
    for platform in PLATFORMS.values():
        for suffix in (".md", ".es.md"):
            assert (ROOT / "docs" / "guides" / f"{platform.guide}{suffix}").is_file()


def test_links_between_documents_exist() -> None:
    broken = [
        f"{doc.relative_to(ROOT).as_posix()}: {link}"
        for doc in DOCS
        for link in re.findall(r"\]\((?!https?:|mailto:|#)([^)#\s]+)", doc.read_text(encoding="utf-8"))
        if not (doc.parent / link).exists()
    ]
    assert not broken


def test_the_map_in_claude_md_is_real() -> None:
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").split("```")[1]
    paths = re.findall(r"(?m)^([\w./<>-]+)  ", text)
    assert "tvopt/core/" in paths
    missing = [p for p in paths if "<" not in p and p != "private/" and not (ROOT / p).exists()]
    assert not missing


def _commands() -> set[str]:
    for action in build_parser()._actions:  # pyright: ignore[reportPrivateUsage]
        if isinstance(action, argparse._SubParsersAction):  # pyright: ignore[reportPrivateUsage]
            return set(action.choices or ())  # pyright: ignore[reportUnknownArgumentType, reportUnknownMemberType]
    return set()


def test_skills_only_name_commands_that_exist() -> None:
    named = {
        (skill.relative_to(ROOT).as_posix(), word)
        for skill in SKILLS
        for word in re.findall(r"run\.py ([a-z][a-z-]*)", skill.read_text(encoding="utf-8"))
    }
    assert named
    assert not {(where, word) for where, word in named if word not in _commands()}


def test_a_skill_stays_short() -> None:
    """Lo que se lee siempre es poco; el detalle va en archivos aparte, que se leen solo si hacen falta."""
    for skill in SKILLS:
        limit = 7000 if skill.name == "SKILL.md" else 4500
        assert len(skill.read_bytes()) <= limit, f"{skill.relative_to(ROOT)}: divide el contenido"
