"""run.py setup, scan y detect: instalar adb comprobado, reconocer teles por lo que contestan y elegir su perfil."""

from __future__ import annotations

import hashlib
import io
import json
import threading
import zipfile
from collections.abc import Mapping
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import cast

import pytest
from conftest import FakeTv

from tvopt import cli
from tvopt.core import current, tools
from tvopt.core.log import Fail, Log
from tvopt.core.tools import adb_name, tools_dir
from tvopt.platforms.android import detect
from tvopt.platforms.android.adb import Adb
from tvopt.setup import deps, scan


def _zip() -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(f"platform-tools/{adb_name()}", b"adb")
    return out.getvalue()


def _index(sha1: str) -> bytes:
    def package(channel: str, version: int) -> str:
        archives = "".join(
            f"<archive><complete><checksum type='sha1'>{sha1}</checksum><url>pt-{version}-{host}.zip</url></complete>"
            f"<host-os>{host}</host-os></archive>"
            for host in ("linux", "macosx", "windows")
        )
        return (
            f"<remotePackage path='platform-tools'><revision><major>{version}</major><minor>0</minor><micro>3</micro>"
            f"</revision><channelRef ref='{channel}'/><archives>{archives}</archives></remotePackage>"
        )

    return f"<r>{package('channel-2', 99)}{package('channel-0', 37)}</r>".encode()


@pytest.mark.parametrize(("platform", "host"), [("win32", "windows"), ("darwin", "macosx"), ("linux", "linux")])
def test_picks_the_stable_version_for_each_system(platform: str, host: str) -> None:
    got = deps.platform_tools(_index("a" * 40), platform)
    assert got.version == "37.0.3" and got.url == f"{deps.GOOGLE}pt-37-{host}.zip"


def test_installs_adb_once(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", "")
    monkeypatch.delenv("ADB", raising=False)
    data = _zip()
    index = _index(hashlib.sha1(data).hexdigest())
    asked: list[str] = []

    def get(url: str) -> bytes:
        asked.append(url)
        return index if url == deps.INDEX else data

    adb = deps.ensure_adb(Log(), get)
    assert Path(adb).read_bytes() == b"adb"
    assert deps.ensure_adb(Log(), get) == adb and len(asked) == 2, "la segunda vez no descarga nada"


def test_an_adb_too_old_does_not_count(monkeypatch: pytest.MonkeyPatch) -> None:
    # Un adb 1.0.32 olvidado en el PATH rompía la medida, y setup lo daba por bueno.
    monkeypatch.delenv("ADB", raising=False)
    monkeypatch.setattr(tools.shutil, "which", lambda _name: "viejo")
    release: list[int | None] = [32]
    monkeypatch.setattr(tools, "adb_release", lambda _path: release[0])
    assert tools.find_adb() is None
    own = tools_dir() / "platform-tools" / adb_name()
    own.parent.mkdir(parents=True)
    own.write_bytes(b"adb")
    assert tools.find_adb() == str(own)
    for release[0] in (41, None):  # moderno, o no dice su versión: se usa el de siempre
        assert tools.find_adb() == "viejo"


def test_a_wrong_checksum_installs_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", "")
    monkeypatch.delenv("ADB", raising=False)
    with pytest.raises(Fail):
        deps.ensure_adb(Log(), lambda url: _index("0" * 40) if url == deps.INDEX else _zip())
    assert not tools_dir().exists()


def _cast(display: bool) -> str:
    info = {"manufacturer": "TCL", "model_name": "Smart\x1b TV", "capabilities": {"display_supported": display}}
    return json.dumps({"name": "Salón", "device_info": info})


@pytest.mark.parametrize(
    ("answers", "platform", "ready"),
    [
        ({5555: ""}, "android", True),
        ({8008: _cast(True)}, "android", False),
        ({8001: '{"device": {"modelName": "QE55", "developerMode": "1"}}'}, "tizen", True),
        ({3000: "Hello world\n"}, "webos", False),
        ({3000: "Hello world\n", 9922: ""}, "webos", True),
    ],
)
def test_recognises_each_system(answers: dict[int, str], platform: str, ready: bool) -> None:
    tv = scan.identify("tele", answers)
    assert tv is not None and (tv.platform, tv.ready) == (platform, ready)


@pytest.mark.parametrize(
    "answers", [{8008: _cast(False)}, {8008: "<html>"}, {3000: "<title>Grafana</title>"}, {8001: "[]"}]
)
def test_speakers_and_other_servers_are_not_tvs(answers: dict[int, str]) -> None:
    assert scan.identify("otro", answers) is None


def test_what_a_device_says_is_cleaned() -> None:
    tv = scan.identify("tele", {8008: _cast(True)})
    assert tv is not None and tv.model == "Smart TV"


def test_scans_a_real_socket(monkeypatch: pytest.MonkeyPatch) -> None:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"device": {"modelName": "QE55"}}')

        def log_message(self, format: str, *args: object) -> None:
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_port
    monkeypatch.setattr(scan, "SAMSUNG", port)
    monkeypatch.setattr(scan, "PORTS", (port,))
    monkeypatch.setattr(scan, "PATHS", {port: "/api/v2/"})
    try:
        assert [tv.model for tv in scan.scan(["127.0.0.1"])] == ["QE55"]
    finally:
        server.shutdown()
        server.server_close()


class _Tv:
    serial = "tele:5555"

    def __init__(self, props: Mapping[str, str]) -> None:
        self.props = props
        self.apps = "1 activities found:\n  priority=0 isDefault=false\n  com.netflix.ninja/.MainActivity\n"

    def batch(self, sections: Mapping[str, str], timeout: float = 120) -> dict[str, str]:
        got = {k: self.props.get(cmd.removeprefix("getprop "), "") for k, cmd in sections.items()}
        return {**got, "apps": self.apps, "third": "package:com.b\n"}

    def shell(self, script: str, timeout: float = 120) -> str:
        return "priority=0\ncom.stock/.Home\n"


def test_detect_finds_the_profile_or_the_closest_ones(fake_tv: FakeTv) -> None:
    props = {"persist.tcl.client_type": "TEST-CLIENT", "ro.product.manufacturer": "TCL", "ro.serialno": "S"}
    got = detect.detect(cast("Adb", _Tv(props)), fake_tv.profiles)
    assert (got["profile"], got["home"], got["apps"]) == ("test", "com.stock", ["com.netflix.ninja"])
    assert "S" not in got.values(), "el número de serie no sale"
    other = detect.detect(cast("Adb", _Tv({**props, "persist.tcl.client_type": "X"})), fake_tv.profiles)
    old = _Tv(props)
    old.apps = "Unknown command\n"  # Android antiguo: valen las instaladas por la persona
    assert detect.detect(cast("Adb", old), fake_tv.profiles)["apps"] == ["com.b"]
    assert other["profile"] is None and other["similar"] == ["test"]


def test_the_current_tv_fills_in_serial_and_profile(fake_tv: FakeTv, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TV_SERIAL")
    assert cli.main(["medir"]) == 2
    current.save("fake:5555", "test")
    assert cli.main(["medir"]) == 0
    monkeypatch.setenv("TV_SERIAL", "otra:5555")
    assert current.serial() == "otra:5555" and current.serial("dada:1") == "dada:1"


def test_a_phone_is_told_to_install_its_own_adb(monkeypatch: pytest.MonkeyPatch) -> None:
    # Google solo publica adb para PC: el de un móvil o una Raspberry no arrancaría.
    monkeypatch.setenv("PATH", "")
    monkeypatch.delenv("ADB", raising=False)
    monkeypatch.setattr(deps.sys, "platform", "linux")
    monkeypatch.setattr(deps.platform, "machine", lambda: "aarch64")
    with pytest.raises(Fail, match="apt install adb"):
        deps.ensure_adb(Log(), lambda url: pytest.fail(f"no debe descargar {url}"))
