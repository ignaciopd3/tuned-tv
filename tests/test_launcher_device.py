"""Launcher: qué hay que instalar, comparando huellas, y la lectura de las huellas de la tele."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import pytest
from conftest import FakeTv as FakeTvFiles

from tvopt import cli
from tvopt.core.log import Fail, Log
from tvopt.features.launcher import device, prebuilt
from tvopt.platforms.android.adb import Adb


def test_only_changed_packages_are_installed(tmp_path: Path) -> None:
    same, changed = tmp_path / "same.apk", tmp_path / "changed.apk"
    same.write_bytes(b"igual")
    changed.write_bytes(b"nuevo")
    wanted = {"io.a": same, "io.b": changed, "io.c": changed}
    installed = {"io.a": device.sha256(same), "io.b": "otra"}
    assert device.to_install(wanted, installed) == ["io.b", "io.c"]


def test_reads_installed_hashes() -> None:
    sections = {
        "h0": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08  /data/app/~~x/io.a-1/base.apk",
        "h1": "",
    }
    assert device.parse_hashes(sections, ["io.a", "io.b"]) == {
        "io.a": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"
    }


def test_hash_script_is_one_batch() -> None:
    sections = device.hash_sections(["io.a", "io.b"])
    assert list(sections) == ["h0", "h1"]
    assert "pm path io.a" in sections["h0"] and "sha256sum" in sections["h0"]


def test_home_is_ours_or_the_stock_one_given() -> None:
    ours = "  mResumedActivity: ActivityRecord{1 u0 com.gathin.tvhome/.MainActivity t5}"
    amazon = "  mResumedActivity: ActivityRecord{2 u0 com.amazon.tv.launcher/.ui.HomeActivity_vNext t1}"
    hdmi = "  mResumedActivity: ActivityRecord{3 u0 com.amazon.tv.inputpreference.service/.TvInputActivity t9}"
    stock = (device.LAUNCHER, "com.amazon.tv.launcher")
    assert device.is_home(ours, (device.LAUNCHER,))
    assert not device.is_home(amazon, (device.LAUNCHER,))
    assert device.is_home(amazon, stock)
    assert not device.is_home(hdmi, stock)
    assert not device.is_home("", stock)


def test_first_install_accepts_the_stock_home() -> None:
    """Sin el launcher instalado, esperar a que esté delante no acabaría nunca: vale el inicio de serie."""
    out = "priority=0 preferredOrder=0 match=0x108000 specificIndex=-1 isDefault=true\n"
    out += "com.google.android.apps.tv.launcherx/.home.HomeActivity\n"
    assert device.parse_home(out) == "com.google.android.apps.tv.launcherx"
    assert device.parse_home("No activity found\n") == ""


class _Shell:
    def __init__(self, answer: str) -> None:
        self.answer, self.sent = answer, ""

    def shell(self, script: str, timeout: float = 120) -> str:
        self.sent = script
        return self.answer


def test_keep_alive_grants_and_enables_guard_revival() -> None:
    ok = _Shell("listo\n")
    device.keep_alive(cast(Adb, ok), Log())
    assert "pm grant com.gathin.tvhome android.permission.WRITE_SECURE_SETTINGS" in ok.sent
    assert "appops set com.gathin.tvhome GET_USAGE_STATS allow" in ok.sent
    assert "cmd notification allow_listener com.gathin.tvhome/.GuardRevival" in ok.sent
    with pytest.raises(Fail):
        device.keep_alive(cast(Adb, _Shell("Security exception\nno\n")), Log())


def test_dns_guard_gets_its_permission_or_says_so(capsys: pytest.CaptureFixture[str]) -> None:
    ok = _Shell("listo")
    device.allow_dns_guard(cast(Adb, ok), Log())
    assert "pm grant io.github.ignaciopd3.casa android.permission.WRITE_SECURE_SETTINGS" in ok.sent
    capsys.readouterr()
    device.allow_dns_guard(cast(Adb, _Shell("no")), Log())  # sin él, el resto del launcher sigue
    out = capsys.readouterr()
    assert "DNS" in out.out + out.err


def test_remote_access_gets_its_permission_or_says_so(capsys: pytest.CaptureFixture[str]) -> None:
    ok = _Shell("listo")
    device.allow_remote_access(cast(Adb, ok), Log())
    assert "pm grant io.github.maxhayim.remoteaccess android.permission.WRITE_SECURE_SETTINGS" in ok.sent
    capsys.readouterr()
    device.allow_remote_access(cast(Adb, _Shell("no")), Log())  # sin él, el botón abre Opciones para desarrolladores
    out = capsys.readouterr()
    assert "Remote Access" in out.out + out.err


class FakeTv:
    """Una tele en Python: responde a batch, shell e install, y apunta cada orden que recibe."""

    def __init__(
        self,
        fronts: list[str],
        installed: dict[str, str] | None = None,
        result: tuple[bool, str] = (True, "Success"),
        props: dict[str, str] | None = None,
    ) -> None:
        self.fronts, self.installed, self.result = list(fronts), installed or {}, result
        self.props = props or {}
        self.serial = "1.2.3.4:5555"
        self.sent: list[str] = []
        self.installs: list[Path] = []

    def connect(self) -> None:
        self.sent.append("connect")

    def batch(self, sections: dict[str, str], timeout: float = 120) -> dict[str, str]:
        self.sent.append("batch")
        out: dict[str, str] = {}
        for name, script in sections.items():
            pkg = script.split("pm path ")[1].split()[0]
            out[name] = f"{self.installed[pkg]}  /data/app/{pkg}/base.apk" if pkg in self.installed else ""
        return out

    def shell(self, script: str, timeout: float = 120) -> str:
        self.sent.append(script)
        if "resolve-activity" in script:
            return "priority=0\ncom.google.android.apps.tv.launcherx/.home.HomeActivity\n"
        if "ResumedActivity" in script:
            return self.fronts.pop(0) if len(self.fronts) > 1 else self.fronts[0]
        if script.startswith("getprop "):
            return self.props.get(script.split()[1], "")
        return ""

    def install(self, apk: Path, timeout: float = 600) -> tuple[bool, str]:
        self.sent.append(f"install {apk.name}")
        self.installs.append(apk)
        return self.result


LAUNCHERX = "  mResumedActivity: ActivityRecord{1 u0 com.google.android.apps.tv.launcherx/.home.HomeActivity t5}"
NETFLIX = "  mResumedActivity: ActivityRecord{2 u0 com.netflix.ninja/.MainActivity t7}"


def test_current_home_parses_resolve_activity() -> None:
    assert device.current_home(cast(Adb, FakeTv([LAUNCHERX]))) == "com.google.android.apps.tv.launcherx"


def test_up_to_date_app_is_not_installed(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"igual")
    tv = FakeTv([LAUNCHERX], installed={"io.a": device.sha256(apk)})
    assert device.install(cast(Adb, tv), {"io.a": apk}, set(), Log()) == []
    assert tv.installs == []
    assert "ya tiene estos mismos APK" in capsys.readouterr().err


def test_waits_for_home_before_installing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"nuevo")
    tv = FakeTv([NETFLIX, NETFLIX, LAUNCHERX])
    sleeps: list[float] = []
    original = device.wait_home
    monkeypatch.setattr(device, "wait_home", lambda adb, log, homes: original(adb, log, homes, sleep=sleeps.append))
    homes = (device.LAUNCHER, "com.google.android.apps.tv.launcherx")
    assert device.install(cast(Adb, tv), {"io.a": apk}, set(), Log(), homes=homes) == ["io.a"]
    assert sleeps == [15, 15]
    assert len(tv.installs) == 1
    assert tv.sent.index("install a.apk") > max(i for i, s in enumerate(tv.sent) if "ResumedActivity" in s)


def test_incompatible_signature_is_explained_not_uninstalled(tmp_path: Path) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"nuevo")
    tv = FakeTv([LAUNCHERX], result=(False, "Failure [INSTALL_FAILED_UPDATE_INCOMPATIBLE]"))
    homes = (device.LAUNCHER, "com.google.android.apps.tv.launcherx")
    with pytest.raises(Fail, match="se borrarían sus datos"):
        device.install(cast(Adb, tv), {"io.a": apk}, set(), Log(), homes=homes)
    assert not any("uninstall" in s for s in tv.sent)


def test_the_profile_must_be_the_one_of_the_tv_in_front(
    fake_tv: FakeTvFiles, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Con dos teles, TV_SERIAL puede apuntar a una y el perfil guardado ser el de la otra: no se instala nada."""
    (fake_tv.profile / "launcher").mkdir()
    (fake_tv.profile / "launcher" / "config.json").write_text("{}", encoding="utf-8")
    env = fake_tv.profile / "profile.env"
    env.write_text(env.read_text(encoding="utf-8").replace("TEST-CLIENT", "OTRA-TV"), encoding="utf-8")

    def too_late(*_args: object) -> None:
        raise Fail(9, "ya estaba preparando la instalación")

    monkeypatch.setattr(prebuilt, "load", too_late)
    assert cli.main(["launcher", "--perfil", "test"]) == 3
    assert "no coincide con el perfil" in capsys.readouterr().err
    assert not (fake_tv.tv / "files").exists(), "no se ha enviado nada"
