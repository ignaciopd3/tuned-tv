"""Launcher: lectura de BASE y ADDONS, huella de la caché de APK y cleanyourtv con los parches."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from tvopt.core.log import Fail, Log
from tvopt.features.launcher import source


def _profile(tmp_path: Path, patch: str = "parche 1\n", addons: str = "weather io.x.weather\n") -> Path:
    patches = tmp_path / "launcher" / "patches"
    patches.mkdir(parents=True)
    (patches / "BASE").write_text("https://example.org/cyt.git abc123\n", encoding="utf-8")
    (patches / "0001-a.patch").write_text(patch, encoding="utf-8")
    (patches / "ADDONS").write_text(f"# complementos\n{addons}\n", encoding="utf-8")
    return tmp_path / "launcher"


def test_reads_base_and_addons(tmp_path: Path) -> None:
    src = source.Source.load(_profile(tmp_path))
    assert src.url == "https://example.org/cyt.git" and src.commit == "abc123"
    assert src.addons == (("weather", "io.x.weather"),)
    assert [p.name for p in src.patches] == ["0001-a.patch"]


def test_fingerprint_follows_patches_and_addons(tmp_path: Path) -> None:
    a = source.Source.load(_profile(tmp_path / "a")).fingerprint(b"clave")
    same = source.Source.load(_profile(tmp_path / "b")).fingerprint(b"clave")
    other_patch = source.Source.load(_profile(tmp_path / "c", patch="parche 2\n")).fingerprint(b"clave")
    other_addons = source.Source.load(_profile(tmp_path / "d", addons="casa io.x.casa\n")).fingerprint(b"clave")
    other_key = source.Source.load(_profile(tmp_path / "e")).fingerprint(b"otra")
    assert a == same
    assert len({a, other_patch, other_addons, other_key}) == 4


def test_missing_base_is_a_usage_error(tmp_path: Path) -> None:
    (tmp_path / "launcher").mkdir()
    with pytest.raises(Fail) as e:
        source.Source.load(tmp_path / "launcher")
    assert e.value.code == 2


def test_cache_round_trip(tmp_path: Path) -> None:
    cache = source.ApkCache(tmp_path / "cache")
    built = tmp_path / "out"
    built.mkdir()
    (built / "launcher.apk").write_bytes(b"apk-launcher")
    (built / "weather.apk").write_bytes(b"apk-weather")
    assert cache.get("f1", ("launcher", "weather")) is None
    cache.put("f1", {"launcher": built / "launcher.apk", "weather": built / "weather.apk"})
    got = cache.get("f1", ("launcher", "weather"))
    assert got is not None and got["weather"].read_bytes() == b"apk-weather"
    assert cache.get("f1", ("launcher", "casa")) is None, "si falta un APK, no vale la entrada"


def _git(repo: Path, *args: str) -> str:
    who = ("-c", "user.name=Autor", "-c", "user.email=autor@example.org")
    done = subprocess.run(["git", "-C", str(repo), *who, *args], capture_output=True, text=True, check=True)
    return done.stdout.strip()


def test_checkout_works_without_a_git_identity(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # En el ordenador de otra casa no hay user.name ni user.email, y git am los necesita para el committer.
    upstream = tmp_path / "upstream"
    upstream.mkdir()
    _git(upstream, "init", "-q")
    (upstream / "a.txt").write_text("uno\n", encoding="utf-8")
    _git(upstream, "add", "a.txt")
    _git(upstream, "commit", "-q", "-m", "base")
    base = _git(upstream, "rev-parse", "HEAD")
    (upstream / "a.txt").write_text("dos\n", encoding="utf-8")
    _git(upstream, "commit", "-q", "-am", "cambio")
    patch = Path(_git(upstream, "format-patch", "-1", "-o", str(tmp_path / "patches")))

    empty = tmp_path / "gitconfig"
    empty.write_text("", encoding="utf-8")
    for name in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "EMAIL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")  # que git no se invente una identidad con el nombre del equipo
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "user.useConfigOnly")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "true")

    src = source.Source(str(upstream), base, (patch,), (), f"{upstream} {base}", "")
    cyt = tmp_path / "cyt"
    source.checkout(src, cyt, "tele", Log())
    assert (cyt / "a.txt").read_text(encoding="utf-8") == "dos\n"
    who = subprocess.run(
        ["git", "-C", str(cyt), "log", "-1", "--format=%an|%cn"], capture_output=True, text=True, check=True
    ).stdout.strip()
    assert who == "Autor|tuned-tv", "el autor del parche se conserva; el committer es el fijo, sin tocar la config"


@pytest.mark.skipif(sys.platform == "win32", reason="en Windows se usa gradlew.bat")
def test_builds_when_gradlew_cannot_be_executed(tmp_path: Path) -> None:
    # Un parche hecho en Windows crea gradlew sin permiso de ejecución: así llegó el de Casa.
    module = tmp_path / "addons" / "casa"
    module.mkdir(parents=True)
    out = "app/build/outputs/apk/release"
    (module / "gradlew").write_text(f"#!/bin/sh\nmkdir -p {out} && : > {out}/app-release.apk\n", encoding="utf-8")
    (module / "gradlew").chmod(0o644)
    assert source.build(tmp_path, "addons/casa", Log()).is_file()


def test_household_patches_go_last_and_change_what_is_built(tmp_path: Path) -> None:
    src = source.Source.load(_profile(tmp_path))
    folder = tmp_path / "casa"
    assert src.with_household(folder) == src  # sin carpeta, nada cambia y sirve el launcher ya compilado
    folder.mkdir()
    (folder / "0001-ficha.patch").write_text("ficha\n", encoding="utf-8")
    ours = src.with_household(folder)
    assert [p.name for p in ours.patches] == ["0001-a.patch", "0001-ficha.patch"]
    assert ours.content_id() != src.content_id()
