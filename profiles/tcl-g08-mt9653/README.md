# TCL Smart TV Pro (G08) · MediaTek MT9653 · EU

[Español](README.es.md)

| | |
|---|---|
| Model | TCL 55C755 ("Smart TV Pro", 2023, G08 board, 55", 4K) |
| Identifier (`MATCH_PROP`) | `ro.boot.client_type = TCL-EU-MT9653-S1` |
| Product / device | `G08_4K_GB` / `G08` |
| Chip | MT9689 (`ro.board.platform = merak`) |
| System | Google TV, Android 14, build `UTT2.250416.001 AU02` |
| Memory | 2.4 GB of RAM and 900 MB of swap |
| ABI | `armeabi-v7a` |
| Tested | December 2026 |

## Good to know

- `com.tcl.ttvs`, `com.tcl.interactive` and `com.mediatek.backgrounddetection` stay on, unlike on other TCL sets: they
  carry the live TV panels and standby on this board.
- Voice needs both `com.google.android.katniss` (the mic button) and `com.google.android.tts` (dictation inside apps):
  keep them with `--keep voice`.
- With the key helper on, holding a volume button moves one step at first; after a tap it repeats as usual.
- AirPlay may not show up although it is on: the Apple key is missing (`FairplayKey status = false` in `logcat`). With
  `com.tcl.ttvs` on, open Settings > System > AirPlay and HomeKit Settings > Apple AirPlay and HomeKit once.
- Turned off, it leaves the network within seconds (`tcl_sys_network_standby_enabled = 0`, as it came): neither ADB nor
  Wake-on-LAN turns it on, only the remote.
