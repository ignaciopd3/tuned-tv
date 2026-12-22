# JVC Android TV · Vestel BODRUM · MediaTek m7332

[Español](README.es.md)

| | |
|---|---|
| Brand | JVC (built by Vestel) |
| Model | `ro.product.model` = `Android TV` (generic); product/board `BODRUM`, device `finch` |
| Chip | MediaTek m7332 (`ro.board.platform`) |
| System | Android TV 11 (classic Android TV home, `com.google.android.tvlauncher`), build `RTM5.220609.142` |
| ABI · RAM · panel | armeabi-v7a · 1.4 GB · 1920×1080 |
| Remote | Infrared (`MStar Smart TV IR Receiver`) |
| Match | `ro.oem.key1` = `ATV00004322` |
| Live TV | `com.mediatek.wwtv.tvcenter`, tuner `com.mediatek.tvinput/.tuner.TunerInputService/HW0` |

Same Vestel platform as cleanyourtv's `prosonic-bodrum-finch` (same BODRUM/finch board), `jvc-android-tv-menlo` and
`daewoo-50dm62ua-finch`, whose tested lists this profile was built from.

## What it does and what it costs

- **Telemetry and ads off:** Vestel's reporter and "speed up" cleaner, the partner auto-installer, partner
  attribution, Google feedback.
- **Unused system apps off:** Play Movies, Play Games, TalkBack, calendar, printing, backups, test shims, Secure
  Element.
- **Caution level (`--include-caution`):** Google Assistant and voice search (the mic button stops working), Google
  text-to-speech, the Backdrop screensaver, YouTube Music, Netflix, Vestel's e-manual, the stock home's
  recommendations and MediaTek's Bluetooth remote pairing (`com.mediatek.autopair`: the stock remote is infrared; a
  Bluetooth remote can no longer be paired).
- **Settings:** window and transition animations at 0.25, the clean home's clock as screensaver, private DNS with ad
  and tracker blocking (ControlD p2).
- **App permissions:** Prime Video, YouTube and the other streaming apps get no background work, so they no longer start on
  their own at boot. They open as before when pressed.
- **Quieter logs:** MediaTek's TV service wrote ~93 debug lines a second about the video mode; set to warnings only.
- **Clean home** with one photo a day as background, weather, Remote Access and the home automation
  add-on.

Kept on purpose: `fusion.android.tv.demo` (the Input button), `com.mediatek.android.leanbacklauncher.partnercustomizer`
(without it `com.mediatek.tv.service` loops at boot), `com.mediatek.wwtv.mediaplayer` (disabled, `com.vestel.tv.service`
polls it every 4.5 s), `com.google.android.tungsten.setupwraith` (may own the saved Wi-Fi; it does not claim Home on
this firmware), Chromecast, the remote firmware updater.

## Good to know

- **1.4 GB is tight.** On the first cold boot after the clean-up, memory pressure reached 50 % and the clean home
  froze (ANR) while loading its photo wallpaper and clock photo at the same time as Prime Video, YouTube and the Play
  Store started on their own. With the plain background and no background work for those apps, the next cold boot had
  one low-memory kill instead of ten and no freeze. The photo came back later, one a day
  (`wallpaper_rotation_minutes` 1440); the figures in results.md are from before that.
- **`animator_duration_scale` is not set:** `com.mediatek.tv.service` (`BootupReceiver`) writes `0.6` back at every
  boot from its own configuration, and that cannot be changed without root.
- **No manufacturer app updater** on this firmware: system updates live in Settings.
- **No screenshots while live TV is on screen** (`screencap` returns an empty file). `uiautomator dump` still reads the
  TV app's menus.
- **Channel order:** ADB cannot write the channel list. The TV app's editor (channel list → red button → *Movimiento de
  canal*) works over ADB: OK ticks a channel, on the target row the blue button and *Sí* move it there; red and green
  page by 10.
- **`com.google.android.tv.remote.service`** (phone as a remote) stays: it is in `lib/protected.list`.

## Clean home

Dock: live TV and the streaming apps in use, in `launcher/config.json`. Remote Access is visible in the app library
(not in `hidden_apps`), so someone at the TV can reopen network debugging with two OK presses.

## Results

See [results.md](results.md).

## Use and undo

```powershell
uv run run.py engine --profile jvc-bodrum-m7332 --action all --include-caution --dry-run   # the plan
uv run run.py launcher --profile jvc-bodrum-m7332
uv run run.py engine --profile jvc-bodrum-m7332 --action all --include-caution
adb shell pm disable-user --user 0 com.google.android.tvlauncher   # the stock home, last
uv run run.py check --profile jvc-bodrum-m7332 --include-caution
```

Back to the stock home first, then the engine's rollback:

```powershell
adb shell pm enable com.google.android.tvlauncher
adb shell cmd package set-home-activity --user 0 com.google.android.tvlauncher/.MainActivity
uv run run.py engine --profile jvc-bodrum-m7332 --action rollback --all
```
