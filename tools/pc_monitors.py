#!/usr/bin/env python3
"""Apaga o enciende los monitores del PC por DDC/CI (código VCP D6), sin tocar la configuración de pantallas.

Windows sigue creyendo que están encendidos, así que una transmisión a la tele (Sunshine) no se entera. Sin
controladores y sin permisos de administrador. Solo Windows.

Uso: USAGE, más abajo.
"""
import ctypes
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # para tvopt.core.i18n al lanzarlo como script
from tvopt.core.i18n import tr  # noqa: E402

USAGE = """Uso:  python tools/pc_monitors.py status | off | on | toggle | pad  [pantalla]
  status: lo que dice cada monitor (modo de energía y los modos que anuncia). Tarda unos segundos por monitor.
  off, on: apaga o enciende.
  toggle: apaga si hay alguno encendido; si no, enciende. Para un atajo de teclado.
  pad: como toggle, pero solo apaga si hay un aparato conectado a Sunshine. Para un botón del mando.
  pantalla: solo ese monitor, con el nombre que da status (el que acaba en DISPLAY1, DISPLAY2…).
"""
ACTIONS = ("status", "off", "on", "toggle", "pad")
POWER = 0xD6  # modo de energía del monitor
ON, STANDBY, OFF = 1, 4, 5  # 5 = apagado, como pulsar su botón (para el monitor que no admite el reposo)
VIDEO_PORT = 47998  # shortcut: puerto de vídeo de Sunshine por defecto (47989 + 9) y solo IPv4; cambiar si se cambia allí


def udp_ports(table: bytes) -> set[int]:
    """Puertos UDP abiertos, de la tabla de GetExtendedUdpTable: nº de filas (4 bytes) y filas de 12 bytes
    (dirección, puerto en orden de red, proceso)."""
    rows = int.from_bytes(table[:4], "little")
    return {int.from_bytes(table[8 + 12 * i : 10 + 12 * i], "big") for i in range(rows)}


def decide(action: str, any_on: bool, streaming: bool) -> str | None:
    """Qué hacen toggle y pad: «off», «on» o nada (pad con los monitores encendidos y sin nadie conectado)."""
    if action == "pad" and any_on and not streaming:
        return None
    return "off" if any_on else "on"


if sys.platform == "win32":
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    dxva2 = ctypes.WinDLL("dxva2", use_last_error=True)

    class PhysicalMonitor(ctypes.Structure):
        _fields_ = [("handle", wintypes.HANDLE), ("description", wintypes.WCHAR * 128)]

    class MonitorInfo(ctypes.Structure):
        _fields_ = [
            ("size", wintypes.DWORD),
            ("monitor", wintypes.RECT),
            ("work", wintypes.RECT),
            ("flags", wintypes.DWORD),
            ("device", wintypes.WCHAR * 32),
        ]

    EnumProc = ctypes.WINFUNCTYPE(
        wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM
    )
    user32.EnumDisplayMonitors.argtypes = [wintypes.HDC, ctypes.POINTER(wintypes.RECT), EnumProc, wintypes.LPARAM]
    user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MonitorInfo)]
    dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR.argtypes = [wintypes.HMONITOR, ctypes.POINTER(wintypes.DWORD)]
    dxva2.GetPhysicalMonitorsFromHMONITOR.argtypes = [
        wintypes.HMONITOR,
        wintypes.DWORD,
        ctypes.POINTER(PhysicalMonitor),
    ]
    dxva2.GetVCPFeatureAndVCPFeatureReply.argtypes = [
        wintypes.HANDLE,
        wintypes.BYTE,
        ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD),
    ]
    dxva2.SetVCPFeature.argtypes = [wintypes.HANDLE, wintypes.BYTE, wintypes.DWORD]
    dxva2.GetCapabilitiesStringLength.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    dxva2.CapabilitiesRequestAndCapabilitiesReply.argtypes = [wintypes.HANDLE, ctypes.c_char_p, wintypes.DWORD]

    def monitors() -> list[tuple[str, PhysicalMonitor]]:
        """(nombre de pantalla de Windows, monitor físico) de cada monitor activo."""
        handles: list[int] = []

        def collect(hmon, _hdc, _rect, _lparam):
            handles.append(hmon)
            return True

        user32.EnumDisplayMonitors(None, None, EnumProc(collect), 0)
        found = []
        for hmon in handles:
            info = MonitorInfo(size=ctypes.sizeof(MonitorInfo))
            user32.GetMonitorInfoW(hmon, ctypes.byref(info))
            count = wintypes.DWORD()
            if not dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR(hmon, ctypes.byref(count)) or not count.value:
                continue
            physical = (PhysicalMonitor * count.value)()
            if dxva2.GetPhysicalMonitorsFromHMONITOR(hmon, count.value, physical):
                found += [(info.device, p) for p in physical]
        return found

    def power(mon: PhysicalMonitor) -> int | None:
        """Modo de energía que dice el monitor, o None si no contesta (apagado, o sin DDC/CI)."""
        current, maximum = wintypes.DWORD(), wintypes.DWORD()
        ok = dxva2.GetVCPFeatureAndVCPFeatureReply(mon.handle, POWER, None, ctypes.byref(current), ctypes.byref(maximum))
        return current.value & 0xFF if ok else None

    def capabilities(mon: PhysicalMonitor) -> str:
        length = wintypes.DWORD()
        if not dxva2.GetCapabilitiesStringLength(mon.handle, ctypes.byref(length)) or not length.value:
            return ""
        buf = ctypes.create_string_buffer(length.value)
        ok = dxva2.CapabilitiesRequestAndCapabilitiesReply(mon.handle, buf, length)
        return buf.value.decode("ascii", "replace") if ok else ""

    def turn_off(mon: PhysicalMonitor) -> bool:
        """Reposo; el monitor que no lo admite sigue diciendo «encendido» y recibe la orden de apagado.

        Así no hay que pedirle las capacidades, que tarda varios segundos por monitor."""
        ok = dxva2.SetVCPFeature(mon.handle, POWER, STANDBY)
        time.sleep(0.4)
        if power(mon) == ON:
            ok = dxva2.SetVCPFeature(mon.handle, POWER, OFF)
        return bool(ok)

    def streaming() -> bool:
        """Hay un aparato conectado a Sunshine: su puerto UDP de vídeo solo existe mientras transmite."""
        iphlpapi = ctypes.WinDLL("iphlpapi")
        size = wintypes.DWORD(0)
        iphlpapi.GetExtendedUdpTable(None, ctypes.byref(size), False, 2, 1, 0)  # IPv4, filas con dueño
        table = ctypes.create_string_buffer(size.value)
        if iphlpapi.GetExtendedUdpTable(table, ctypes.byref(size), False, 2, 1, 0):
            return False
        return VIDEO_PORT in udp_ports(table.raw)


def main() -> int:
    action = sys.argv[1] if len(sys.argv) > 1 else "status"
    only = sys.argv[2].upper() if len(sys.argv) > 2 else ""
    if action not in ACTIONS:
        sys.exit(tr(USAGE))
    if sys.platform != "win32":
        sys.exit(tr("Solo funciona en Windows"))
    found = [(device, mon) for device, mon in monitors() if device.upper().endswith(only)]
    if action in ("toggle", "pad"):  # apagado, un monitor contesta otro modo o no contesta
        todo = decide(action, any(power(mon) == ON for _, mon in found), streaming())
        if todo is None:
            return 0
        action = todo
    failed = 0
    for device, mon in found:
        if action == "status":
            caps = capabilities(mon)
            at = caps.upper().find("D6(")
            modes = caps[at : caps.find(")", at) + 1] if at >= 0 else tr("no anuncia D6")
            print(f"{device} | {mon.description} | {tr('energía')}: {power(mon)} | {modes}")
            continue
        ok = bool(dxva2.SetVCPFeature(mon.handle, POWER, ON)) if action == "on" else turn_off(mon)
        print(f"{device} | {action}: " + (tr("orden aceptada") if ok else tr("el monitor no la acepta")))
        failed += not ok
    time.sleep(0.2)
    return failed


if __name__ == "__main__":
    sys.exit(main())
