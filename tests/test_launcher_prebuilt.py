"""El launcher ya compilado: solo vale para estas fuentes, esta firma y estos bytes exactos."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, cast

import pytest

from tvopt.core.log import Fail, Log
from tvopt.features.launcher import prebuilt
from tvopt.features.launcher.source import Source
from tvopt.platforms.android.adb import Adb

CERT = "c" * 64
URL = "https://github.com/o/r/releases/download/launcher-1"


def _launcher(tmp_path: Path, **changes: object) -> tuple[Path, Source]:
    folder = tmp_path / "launcher"
    (folder / "patches").mkdir(parents=True)
    (folder / "patches" / "BASE").write_text("https://example.org/cyt.git abc123\n", encoding="utf-8")
    src = Source.load(folder)
    data: dict[str, object] = {
        "source": src.content_id(),
        "url": URL,
        "cert_sha256": CERT,
        "apks": {"launcher": hashlib.sha256(b"apk").hexdigest()},
    }
    (folder / "prebuilt.json").write_text(json.dumps({**data, **changes}), encoding="utf-8")
    return folder, src


def _signed(monkeypatch: pytest.MonkeyPatch) -> None:
    """La firma de un APK de mentira es la que lleva escrita."""

    def certs(path: Path) -> set[str]:
        return {path.read_text(encoding="utf-8").partition(":")[2] or CERT}

    monkeypatch.setattr(prebuilt, "_certs", certs)


class _Http:
    def __init__(self, body: bytes) -> None:
        self.body, self.asked = body, list[str]()

    def json(self, url: str) -> Any:
        raise AssertionError(url)

    def download(self, url: str, dest: Path, host: str | None) -> None:
        self.asked.append(url)
        dest.write_bytes(self.body)


def test_only_for_these_sources(tmp_path: Path) -> None:
    folder, src = _launcher(tmp_path)
    assert prebuilt.load(folder, src) is not None
    (folder / "patches" / "0001-mio.patch").write_text("un cambio\n", encoding="utf-8")
    assert prebuilt.load(folder, Source.load(folder)) is None, "con un parche distinto, se compila"
    (folder / "prebuilt.json").unlink()
    assert prebuilt.load(folder, src) is None


@pytest.mark.parametrize(
    "bad", [{"url": "http://github.com/o/r"}, {"cert_sha256": "x"}, {"apks": {}}, {"apks": {"launcher": "x"}}]
)
def test_a_bad_file_is_refused(tmp_path: Path, bad: dict[str, object]) -> None:
    folder, src = _launcher(tmp_path, **bad)
    with pytest.raises(Fail):
        prebuilt.load(folder, src)


def test_downloads_once_and_only_what_is_pinned(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _signed(monkeypatch)
    folder, src = _launcher(tmp_path)
    ready = prebuilt.load(folder, src)
    assert ready is not None
    with pytest.raises(Fail):
        prebuilt.fetch(ready, tmp_path / "cache", _Http(b"otra cosa"), Log())
    assert not list((tmp_path / "cache").rglob("*.apk"))
    http = _Http(b"apk")
    for _ in range(2):
        assert prebuilt.fetch(ready, tmp_path / "cache", http, Log())["launcher"].read_bytes() == b"apk"
    assert http.asked == [f"{URL}/launcher.apk"]


@pytest.mark.parametrize(
    ("installed", "fits"),
    [({}, True), ({"com.a": CERT}, True), ({"com.a": CERT, "com.b": "d" * 64}, False)],
)
def test_a_tv_signed_with_another_key_keeps_its_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, installed: dict[str, str], fits: bool
) -> None:
    _signed(monkeypatch)

    class Tv:
        def batch(self, sections: dict[str, str]) -> dict[str, str]:
            return {k: next((p for p in installed if p in cmd), "") for k, cmd in sections.items()}

        def pull(self, remote: str, local: Path) -> bool:
            local.write_text(f"apk:{installed[remote]}", encoding="utf-8")
            return True

    folder, src = _launcher(tmp_path)
    ready = prebuilt.load(folder, src)
    assert ready is not None
    assert prebuilt.fits(cast("Adb", Tv()), ready, ["com.a", "com.b"]) is fits
