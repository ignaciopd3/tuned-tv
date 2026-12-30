# TCL Smart TV Pro (G08) · MediaTek MT9653 · EU

[English](README.md)

| | |
|---|---|
| Modelo | TCL 55C755 («Smart TV Pro», 2023, placa G08, 55", 4K) |
| Identificador (`MATCH_PROP`) | `ro.boot.client_type = TCL-EU-MT9653-S1` |
| Producto / dispositivo | `G08_4K_GB` / `G08` |
| Chip | MT9689 (`ro.board.platform = merak`) |
| Sistema | Google TV, Android 14, build `UTT2.250416.001 AU02` |
| Memoria | 2,4 GB de RAM y 900 MB de intercambio |
| ABI | `armeabi-v7a` |
| Probado | Diciembre de 2026 |

## Conviene saber

- `com.tcl.ttvs`, `com.tcl.interactive` y `com.mediatek.backgrounddetection` se quedan, al revés que en otras TCL: en
  esta placa llevan los paneles de la TV en directo y el reposo.
- La voz necesita `com.google.android.katniss` (el botón del micro) y `com.google.android.tts` (el dictado dentro de las
  apps): se conservan con `--keep voice`.
- Con el ayudante del mando activo, mantener pulsado el volumen sube un paso la primera vez; tras un toque, repite como
  siempre.
- Android 14 llama `AUTO_START` al permiso de arranque de TCL; lo da `appops.conf`.
- Si la tele ya llevaba un cleanyourtv más nuevo o con otra firma: `stock-home on`, `launcher --remove`, `launcher`,
  `motor --action all` y `stock-home off`.
- AirPlay puede no aparecer aunque esté activo: falta la clave de Apple (`FairplayKey status = false` en `logcat`). Con
  `com.tcl.ttvs` activo, abre una vez Ajustes → Sistema → Ajustes de AirPlay y HomeKit → Apple AirPlay y HomeKit.
- Apagada, sale de la red en segundos (`tcl_sys_network_standby_enabled = 0`, así venía): ni ADB ni Wake-on-LAN la
  encienden, hace falta el mando.
