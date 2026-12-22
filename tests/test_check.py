"""run.py comprobar: los puntos de cada parte, con una tele de Python (la simulada de Bash no sabe de pm path)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, cast

from tvopt.core.contracts import Snap
from tvopt.features import apps
from tvopt.features.launcher import device, source
from tvopt.platforms.android import check, engine
from tvopt.platforms.android.adb import Adb, AdbError

HOME_OUT = "priority=0 isDefault=true\n{pkg}/.Main\n"


class FakeTv:
    """Responde a lo que pregunta check: pm path, versionCode y el inicio actual."""

    def __init__(
        self, installed: dict[str, int], home: str = device.LAUNCHER, down: bool = False, granted: bool = True
    ) -> None:
        self.installed, self.home, self.down, self.granted = installed, home, down, granted

    def batch(self, sections: dict[str, str], timeout: float = 120) -> dict[str, str]:
        if self.down:
            raise AdbError("sin respuesta")
        out: dict[str, str] = {}
        for name, cmd in sections.items():
            pkg = cmd.split()[2]
            if name == "g":
                out[name] = "1" if self.granted and pkg in self.installed else "0"
            elif pkg in self.installed:
                out[name] = (
                    f"package:/data/app/{pkg}/base.apk"
                    if name[0] == "p"
                    else f"versionCode={self.installed[pkg]} minSdk=21"
                )
            else:
                out[name] = ""
        return out

    def shell(self, script: str, timeout: float = 120) -> str:
        if self.down:
            raise AdbError("sin respuesta")
        return HOME_OUT.format(pkg=self.home)


def _adb(tv: FakeTv) -> Adb:
    return cast("Adb", tv)


def _launcher_profile(tmp_path: Path, config: dict[str, object] | None = None) -> Path:
    (tmp_path / "launcher").mkdir()
    (tmp_path / "launcher" / "config.json").write_text(json.dumps(config or {}), encoding="utf-8")
    return tmp_path


def _addons() -> list[str]:
    return [pkg for _n, pkg in source.Source.load(check.SHARED_LAUNCHER).addons]


def test_render_marks() -> None:
    assert check.render([check.Item(True, "a"), check.Item(False, "b"), check.Item(None, "c")]) == "✓ a\n✗ b\ni c\n"


def test_profile_items() -> None:
    assert [i.ok for i in check.profile_items(())] == [True]
    lines = ("pkg com.bloat.ads disable enabled",)
    got = check.profile_items(lines)
    assert [i.ok for i in got] == [False] and "com.bloat.ads" in got[0].text


def test_profile_items_never_lose_a_line() -> None:
    """Si describe no da una fila por línea del plan, salen las líneas tal cual: ninguna se queda sin su ✗."""
    lines = ("pkg com.bloat.ads disable enabled", "rare com.x y z")
    got = check.profile_items(lines)
    assert [i.ok for i in got] == [False, False]
    assert [i.text for i in got] == list(lines)


def test_no_launcher_config_means_no_launcher_items(tmp_path: Path) -> None:
    assert check.launcher_items(_adb(FakeTv({})), tmp_path) == []


def test_launcher_all_there(tmp_path: Path) -> None:
    tv = FakeTv({p: 1 for p in [device.LAUNCHER, *_addons()]})
    items = check.launcher_items(_adb(tv), _launcher_profile(tmp_path))
    assert items and all(i.ok is True for i in items)


def test_launcher_missing_addon_and_wrong_home(tmp_path: Path) -> None:
    pkgs = [device.LAUNCHER, *_addons()]
    tv = FakeTv({p: 1 for p in pkgs[:-1]} if len(pkgs) > 1 else {}, home="com.google.android.apps.tv.launcherx")
    items = check.launcher_items(_adb(tv), _launcher_profile(tmp_path))
    texts = [i.text for i in items if i.ok is False]
    assert any(pkgs[-1] in t or "Launcher" in t for t in texts)
    assert any("launcherx" in t for t in texts), "el inicio equivocado es un ✗"


def test_fire_os_home_is_info_not_failure(tmp_path: Path) -> None:
    tv = FakeTv({p: 1 for p in [device.LAUNCHER, *_addons()]}, home="com.amazon.tv.launcher")
    items = check.launcher_items(
        _adb(tv), _launcher_profile(tmp_path, {"stock_home_redirect": "com.amazon.tv.launcher"})
    )
    assert not any(i.ok is False for i in items)
    assert any(i.ok is None and "Fire OS" in i.text for i in items)


def test_launcher_unreadable_tv_is_a_failure_not_a_traceback(tmp_path: Path) -> None:
    items = check.launcher_items(_adb(FakeTv({}, down=True)), _launcher_profile(tmp_path))
    assert [i.ok for i in items] == [False] and "sin respuesta" in items[0].text


class _Http:
    def __init__(self, names: list[str] | None = None, fail: bool = False) -> None:
        self.names, self.fail = names or [], fail

    def json(self, url: str) -> Any:
        if self.fail:
            raise apps.AppError("sin red")
        repo = re.search(r"repos/([^/]+/[^/]+)/", url)
        assert repo
        return {
            "assets": [
                {
                    "name": n,
                    "browser_download_url": f"https://github.com/{repo.group(1)}/releases/download/t/{n}",
                    "digest": "sha256:" + "a" * 64,
                }
                for n in self.names
            ]
        }

    def download(self, url: str, dest: Path, host: str | None) -> None:
        raise AssertionError("comprobar no descarga")


def _app(source: apps.GithubSource | apps.UrlSource | None = None) -> apps.App:
    src = source or apps.GithubSource("o/r", "t", r"beta_(\d+)\.apk")
    return apps.App("demo", "io.demo", {"en": "D", "es": "D"}, {"en": "d", "es": "d"}, "0" * 64, src)


def test_app_missing_is_failure() -> None:
    assert [i.ok for i in check.apps_items(_adb(FakeTv({})), [_app()], None)] == [False]


def test_app_installed_without_network() -> None:
    assert [i.ok for i in check.apps_items(_adb(FakeTv({"io.demo": 100})), [_app()], None)] == [True]


def test_app_newer_version_is_info() -> None:
    items = check.apps_items(_adb(FakeTv({"io.demo": 100})), [_app()], _Http(["beta_150.apk", "beta_120.apk"]))
    assert [i.ok for i in items] == [True, None] and "150" in items[1].text


def test_app_up_to_date_has_no_extra_line() -> None:
    items = check.apps_items(_adb(FakeTv({"io.demo": 150})), [_app()], _Http(["beta_150.apk"]))
    assert [i.ok for i in items] == [True]


def test_network_failure_is_info_never_failure() -> None:
    items = check.apps_items(_adb(FakeTv({"io.demo": 100})), [_app()], _Http(fail=True))
    assert [i.ok for i in items] == [True, None]


def test_url_source_only_installed() -> None:
    items = check.apps_items(
        _adb(FakeTv({"io.demo": 1})), [_app(apps.UrlSource("https://x.org/a.apk", "x.org"))], _Http()
    )
    assert [i.ok for i in items] == [True]


def test_apps_unreadable_tv_is_failure() -> None:
    items = check.apps_items(_adb(FakeTv({}, down=True)), [_app()], None)
    assert [i.ok for i in items] == [False]


def test_adb_item_is_information() -> None:
    assert check.adb_item().ok is None


def _wants(**kw: Any) -> engine.Wants:
    return engine.Wants(**kw)


def test_unreadable_appop_of_installed_package_is_failure() -> None:
    w = _wants(ops={"com.a RUN_ANY": "ignore"}, op_order=["com.a RUN_ANY"])
    items = check.plan_items(w, Snap(states={"com.a": "enabled"}, ops={"com.a RUN_ANY": "absent"}))
    assert any(i.ok is False and "com.a" in i.text for i in items)
    assert not any(i.ok is True for i in items), "nunca un ✓ si no se pudo leer"


def test_no_packages_read_is_failure() -> None:
    w = _wants(pkgs={"com.a": "disable"})
    assert any(i.ok is False for i in check.plan_items(w, Snap()))


def test_only_uninstalled_list_read_is_failure() -> None:
    """«pm list packages» vacío y «-u» bien: todo parece «uninstalled», el plan sale vacío; nunca un ✓."""
    w = _wants(pkgs={"com.a": "disable"})
    items = check.plan_items(w, Snap(states={"com.a": "uninstalled", "com.b": "uninstalled"}))
    assert any(i.ok is False and "paquetes" in i.text for i in items)
    assert not any(i.ok is True for i in items)


def test_package_truly_absent_is_not_failure() -> None:
    w = _wants(pkgs={"com.gone": "disable"}, ops={"com.gone X": "ignore"}, op_order=["com.gone X"])
    items = check.plan_items(w, Snap(states={"com.other": "enabled"}, ops={"com.gone X": "absent"}))
    assert not any(i.ok is False for i in items)
    assert any(i.ok is True for i in items) and any(i.ok is None and "com.gone" in i.text for i in items)


def test_remote_access_without_permission_is_failure(tmp_path: Path) -> None:
    tv = FakeTv({p: 1 for p in [device.LAUNCHER, *_addons()]}, granted=False)
    items = check.launcher_items(_adb(tv), _launcher_profile(tmp_path))
    assert any(i.ok is False and "Remote Access" in i.text for i in items)


def test_remote_access_granted_and_hidden_is_info(tmp_path: Path) -> None:
    tv = FakeTv({p: 1 for p in [device.LAUNCHER, *_addons()]})
    items = check.launcher_items(_adb(tv), _launcher_profile(tmp_path, {"hidden_apps": [device.REMOTE_ACCESS]}))
    assert any(i.ok is True and "Remote Access" in i.text for i in items)
    assert any(i.ok is None and "oculto" in i.text for i in items)
    assert not any(i.ok is False for i in items)
