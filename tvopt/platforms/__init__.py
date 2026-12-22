"""Los sistemas de tele que se conocen y lo que se puede hacer en cada uno.

webOS y Tizen no dejan quitar apps ni cambiar el sistema sin root: ahí solo hay guía, no motor.
"""

from __future__ import annotations

from tvopt.core.contracts import Platform

ANDROID = Platform("android", "Android TV / Google TV", "android-tv", ("adb",), engine=True, clean_home="launcher")
FIRE_OS = Platform("fire_os", "Fire OS", "fire-tv", ("adb",), engine=True, clean_home="launcher")
WEBOS = Platform("webos", "LG webOS", "lg-webos", (), engine=False, clean_home="")
TIZEN = Platform("tizen", "Samsung Tizen", "samsung-tizen", (), engine=False, clean_home="")

PLATFORMS = {p.id: p for p in (ANDROID, FIRE_OS, WEBOS, TIZEN)}
