# Xiaomi Mi TV P1 / Q1 (croods) · MediaTek m7632

[Español](README.es.md)

| | |
|---|---|
| Identifier (`MATCH_PROP`) | `ro.product.model = MiTV-MOOQ0` |
| Product / device | `croods` |
| Chip | `m7632` (`ro.board.platform`) |
| System | Android TV 10 (SDK 29), build `QTG3.200305.006`, firmware 5135 |
| Memory | 1.8 GB of RAM |
| ABI | `armeabi-v7a` |
| Connection | ADB over Wi-Fi, port 5555 ([Android TV guide](../../docs/guides/android-tv.md)) |
| Tested | 31 December 2026, on one TV |

## What this profile does

- **Removes** Xiaomi's analytics, PatchWall, Xiaomi TV+, the Mi channels and promotions, the partner app installer, the
  shop demo, TV Manager, the Alexa bridge, Play Games, Play Movies, TalkBack, the calendar and the print spooler
  (`packages.remove`).
- **With `aggressive`**, also Google's Assistant and voice (no voice search or dictation), the stock home's
  recommendations, both stock screensavers, Mi Music and Mi Gallery (`packages.caution`).
- **Keeps** Chromecast, live TV, HDMI, the USB players, the updater and the Bluetooth remote's pairing.
- **Settings:** faster animations, no background Wi-Fi scanning, no error reports, out of Xiaomi's user experience
  program, the launcher's clock as the screensaver and a private DNS with the HaGeZi Ultimate list, which blocks ads
  and trackers.
- **Permissions (`appops.conf`):** the apps that used to start by themselves do no work until someone opens them. Spotify
  and YouTube Music are left out so that they keep playing. Google Meet no longer rings while it is closed.

## Results

In [`results.md`](results.md): swap in use drops from 400 MB, completely full, to 101 MB, and available memory rises from
348 MB to 938 MB. With 1.8 GB of RAM, the full swap is the likely reason why it was slow.

> **Not like for like.** The measurement before had an HDMI input on screen, not Home, so part of the CPU drop (38.2% to
> 4.0%) may come from that.

**Not tried:** the remote's own buttons (Input, Netflix, Prime Video, a held volume) and casting from a phone.

## Good to know

- **Live TV cannot go:** `com.mediatek.wwtv.tvcenter` is also the window of every HDMI input. It is the first tile in the
  dock, as TDT (the antenna); the HDMI inputs are in the inputs menu.
- **The factory test app offers itself as Home** (`com.duokan.factorytest`), so it is disabled before the stock home.
- **The remote's Input button** opened a panel of the stock home. `InputKeyService` opens the clean home's inputs menu
  instead, with `volume_pauses_filter` so that a held volume button keeps repeating (cleanyourtv's notes).
- **HbbTV is turned off with the remote:** the global setting `hbbtv_support` does not change it. It is in live TV → the
  settings button, or `am start -a mitv.action.launch.livetv.settings` → *HbbTV settings* → support and *Do not track*.
- **Channel order:** live TV → `KEYCODE_SETTINGS` → *Edit channels* → *Move channel*. OK picks a channel up, the arrows
  carry it, OK drops it and the others shift by one. `uiautomator dump` reads the list, so ADB can drive it. The
  numbering keeps the gaps left by deleted channels.
- **PatchWall has its own switch:** *Settings → Device Preferences → PatchWall → Set PatchWall as the default
  interface*. Turn it off by hand, like *Usage & diagnostics* and Google's advertising ID
  (`am start -a com.google.android.gms.settings.ADS_PRIVACY`).
- **After power-on the TV returns to its last source**, not to Home (cleanyourtv's notes).

## Use

```bash
export TV_SERIAL=<tv-ip>:5555
uv run run.py engine --profile xiaomi-mitv-mooq0-m7632 --action all --dry-run   # the plan
uv run run.py launcher --profile xiaomi-mitv-mooq0-m7632
uv run run.py engine --profile xiaomi-mitv-mooq0-m7632 --action all
uv run run.py stock-home off                                                     # the stock home, last
```

## Undo

```bash
uv run run.py stock-home on
uv run run.py engine --profile xiaomi-mitv-mooq0-m7632 --action rollback --all
```

## Credits

Notes and starting list: [cleanyourtv](https://github.com/Gathin23/cleanyourtv) (MIT), `examples/xiaomi-mitv-mooq0`.
