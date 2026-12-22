"""Reiniciar el inicio: la accesibilidad acaba siempre como estaba, también si algo falla a medias."""

from __future__ import annotations

import re
from typing import cast

import pytest

from tvopt.core.log import Fail
from tvopt.features.launcher import restart
from tvopt.platforms.android.adb import Adb

OURS = "com.gathin.tvhome/.HomeKeyService"
OTHER = "com.other/com.other.Reader"
BOUND = """  * ServiceRecord{1 u0 com.gathin.tvhome/.HomeKeyService}
    app=ProcessRecord{2 3:com.gathin.tvhome/u0a1}
    * IntentBindRecord{4 CREATE}:
      intent={act=android.accessibilityservice.AccessibilityService cmp=com.gathin.tvhome/.HomeKeyService}
      binder=android.os.BinderProxy@5
      requested=true received=true hasBound=true doRebind=false
      * Client AppBindRecord{6 ProcessRecord{7 8:system/1000}}
"""


class FakeTv:
    def __init__(self, services: str = f"{OTHER}:{OURS}", enabled: str = "1", binds: bool = True) -> None:
        self.services, self.enabled, self.binds = services, enabled, binds
        self.start_fails = False
        self.log: list[str] = []

    def shell_rc(self, script: str, timeout: float = 300) -> tuple[int, str]:
        self.log.append(script)
        if "am get-current-user" in script:
            return 0, "0\n"
        if "get secure enabled_accessibility_services" in script:
            return 0, self.services
        if "get secure accessibility_enabled" in script:
            return 0, self.enabled
        if "resolve-activity" in script:
            return 0, "priority=0\ncom.gathin.tvhome/.MainActivity\n"
        if "force-stop" in script:  # Android quita nuestros servicios de la lista
            self.services = ":".join(s for s in self.services.split(":") if not s.startswith("com.gathin.tvhome/"))
        if "am start" in script and self.start_fails:
            return 0, "Error: Activity not started"
        if "dumpsys" in script:
            return 0, BOUND if self.binds else ""
        puts = re.findall(r"put secure (\w+) (\S+)", script)
        if "cyt_restore" in script:
            puts = puts[:2]  # la función que repone, que es lo que queda al final
        for key, value in puts:
            if key == "enabled_accessibility_services":
                self.services = value.strip("';")
            else:
                self.enabled = value.strip(";")
        return 0, ""


def _restart(tv: FakeTv) -> None:
    restart.restart(cast("Adb", tv), pause=lambda _s: None)


def _state(tv: FakeTv) -> tuple[set[str], str]:
    return set(tv.services.split(":")), tv.enabled


def test_services_come_back_bound() -> None:
    tv = FakeTv()
    _restart(tv)
    assert _state(tv) == ({OTHER, OURS}, "1")
    assert sum("dumpsys" in s for s in tv.log) == 3, "tres lecturas buenas seguidas"


def test_without_our_services_nothing_is_written() -> None:
    tv = FakeTv(services=OTHER)
    _restart(tv)
    assert not any("put secure" in s for s in tv.log)


def test_accessibility_off_stays_off() -> None:
    tv = FakeTv(enabled="0")
    _restart(tv)
    assert _state(tv) == ({OTHER, OURS}, "0")


def test_a_failure_still_leaves_the_list_complete() -> None:
    never, broken = FakeTv(binds=False), FakeTv()
    broken.start_fails = True
    for tv in (never, broken):
        with pytest.raises(Fail):
            _restart(tv)
        assert _state(tv) == ({OTHER, OURS}, "1")


def test_a_service_that_only_runs_is_not_bound() -> None:
    assert restart.bound_services(BOUND, 0) == {"com.gathin.tvhome/com.gathin.tvhome.HomeKeyService"}
    assert not restart.bound_services(BOUND, 10)
    assert not restart.bound_services(BOUND.replace(":system/1000", ":com.x/u0a9"), 0)
    assert not restart.bound_services(BOUND.replace("binder=android.os.BinderProxy@5", "binder=null"), 0)
