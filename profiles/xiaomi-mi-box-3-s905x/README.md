# Xiaomi Mi Box 3 · Amlogic S905X

[Español](README.es.md)

| | |
|---|---|
| Model | `ro.product.model` = `MIBOX3`, device `once` |
| Chip | Amlogic GXL (`ro.board.platform` = `gxl`) |
| System | Android TV 9, build `PI.3934`, security patch 2021-07-05 |
| ABI · RAM · UI | armeabi-v7a · 2 GB · 1920×1080 |
| Remote | Bluetooth (`Xiaomi Remote`, 2717:32b2) |
| Bootloader | Locked (`ro.boot.vbmeta.device_state` = `locked`) |

Streaming box: no HDMI input and no tuner. Based on cleanyourtv's tested `xiaomi-mi-box-3` list.

## What it does and what it costs

- **Telemetry and ads out:** Mi analytics, Alphonso (ad tracking), PatchWall, Mi TV+, promotions and automatic installs.
- **Unused system apps out:** Play Movies, Play Games, TalkBack, camera, calendar, printing and backups.
- **Caution level (`--include-caution`):** Google Assistant and voice search (no dictation), text to speech, the stock
  home's recommendations, Mi casting (Chromecast stays), Netflix, YouTube Music and Live Channels.
- **Settings:** faster animations, the clean home's clock as screensaver, and private DNS that blocks ads (ControlD p2).
- **Permissions:** the streaming apps do no background work; they still open as usual.
- **Microphone button:** shows "Microphone turned off" (`mic_off` in `app_keys`, patch 0049).
  Android keeps that key and asks for a voice search instead, so the launcher answers that request. The microphone on
  YouTube's own search screen still works.

Kept on purpose: Chromecast, the firmware updater, `setupwraith` (it may own the saved Wi-Fi) and Prime Video.
`com.google.android.backdrop` also stays: the firmware turns it back on at every boot.

## Good to know

- **The screen cuts out on some monitors.** On a 21:9 monitor the HDCP 2.2 link kept re-authenticating (`logcat | grep
  hdcp_tx22` → `Receiver requested reauthentication`), at 1080p60 and at 1080p50 with 12-bit colour. The calmest mode
  measured was 1080p50 with 8-bit colour: Settings → Display → Screen resolution, playback mode 1080p50 and colour depth
  off. It survived a cold boot, with no cuts in the first 18 minutes. The cause is not confirmed; try another HDMI cable
  or port too. ADB has no setting for it.
- **No 21:9 output.** The box offers only standard modes, and changing that needs root.
- **`cmd package compile -m speed` did not help here:** Crunchyroll and YouTube opened more slowly than with Android's
  own `speed-profile`.
- **No newer Android:** the bootloader is locked and `PI.3934` is the last firmware seen.

## Results

See [results.md](results.md).

## Use and undo

```powershell
uv run run.py engine --profile xiaomi-mi-box-3-s905x --action all --include-caution --dry-run   # the plan
uv run run.py launcher --profile xiaomi-mi-box-3-s905x
uv run run.py engine --profile xiaomi-mi-box-3-s905x --action all --include-caution
adb shell pm disable-user --user 0 com.google.android.tvlauncher   # the stock home, last
uv run run.py check --profile xiaomi-mi-box-3-s905x --include-caution
```

Back to the stock home first, then the engine's rollback:

```powershell
adb shell pm enable com.google.android.tvlauncher
adb shell cmd package set-home-activity --user 0 com.google.android.tvlauncher/.MainActivity
uv run run.py engine --profile xiaomi-mi-box-3-s905x --action rollback --all
```
