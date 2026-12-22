"""La capa privada (private/): se suma a lo público si está, no hace falta si no, y nunca se publica."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from tvopt.core import privacy
from tvopt.features.launcher import theme
from tvopt.platforms.android import engine

ROOT = Path(__file__).resolve().parent.parent


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_its_files_replace_the_public_ones(tmp_path: Path) -> None:
    public, own = tmp_path / "profiles" / "tele", tmp_path / "private" / "profiles" / "tele"
    _write(public / "packages.remove", "com.ads   # anuncios\n")
    _write(public / "settings.conf", "global a 1\n")
    _write(public / "launcher" / "config.json", '{"title": "de todos"}')
    assert engine.load_wants(public, "all").sets == {"global a": "1"}
    _write(own / "settings.conf", "global a 2\n")
    _write(own / "launcher" / "config.json", '{"title": "de casa"}')
    wants = engine.load_wants(public, "all")
    assert wants.sets == {"global a": "2"} and wants.pkgs == {"com.ads": "disable"}
    assert theme.config(public / "launcher") == {"title": "de casa"}


def test_its_privacy_rules_are_used(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def tracked() -> dict[str, bytes]:
        return {"docs/a.md": b"la tele de Villa Ejemplo\n"}

    monkeypatch.setattr(privacy, "_tracked", tracked)
    assert privacy.main([]) == 0
    _write(tmp_path / "private" / "privacidad.txt", "# casas\nvilla ejemplo\n")
    assert privacy.main([]) == 1
    assert "docs/a.md:1" in capsys.readouterr().out


def test_it_is_never_published() -> None:
    assert privacy.scan({"private/notas.md": b"hola"}), "aunque alguien la añada a la fuerza"
    ignored = subprocess.run(["git", "check-ignore", "-q", "private/notas.md"], cwd=ROOT, check=False)
    assert ignored.returncode == 0
