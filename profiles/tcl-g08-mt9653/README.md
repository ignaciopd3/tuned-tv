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
| ABI | `armeabi-v7a` (32-bit: any APK you install needs an ARMv7 build) |
| Connection | ADB over the network ([Android TV guide](../../docs/guides/android-tv.md)) |
| Also fits | TCL C7L (55"), which reports the same identifier, board and chip |
| Tested | December 2026 (C755) and January 2027 (C7L) |

## What this profile does

**Disables up to 44 packages:** 35 in `packages.remove` and 9 in `packages.caution`. Everything is disabled and can be
undone; nothing is uninstalled.

- **Telemetry:** TCL's log uploader, Safety Guard (tracking and app cleaner), Google feedback and partner attribution,
  and Android 14's ad services (Privacy Sandbox, on-device ad personalization and its federated learning).
- **Ads and promos:** TCL content recommendations, push messages, TCL account nags, the "TCL Home" panel and what it
  pushes to the home screen at every boot, TCL Live (FAST channels with ads), the store demo and the partner app
  auto-installer.
- **Unused preinstalls:** e-manual, repair guide, Alexa, hearing test, Bluetooth "listen alone", TCL's and MediaTek's
  WebView (the system uses Google's), USB media player and gallery, MagiConnect, Play Games, Play Movies (what
  you bought is in YouTube), TalkBack, calendar sync, the one-time initializer, the print spooler and Gboard (this TV
  uses TCL's keyboard).
- **Google's Ambient screensaver** (about 38 MB), replaced by the launcher's clock.
- **Kept on purpose** (`# KEEP` in `packages.caution`): Chromecast, game mode, the remote's updater, the panel behind
  the TCL button, and three packages this board needs (see "Good to know").

**What each level costs** (`run.py choose --level`), with the clean home:

| Level | Packages | What you lose |
|---|---|---|
| `safe` | 31 | Nothing most people miss: Alexa, the hearing test, "listen alone" and the Ambient screensaver |
| `moderate` | 37 | Also the USB media player and gallery, MagiConnect, Play Games, Rakuten TV and YouTube Music |
| `aggressive` | 44 | Also the voice assistant and dictation, AirPlay, Miracast and the screen reader |

With `aggressive`, `--keep voice cast` saves the voice and AirPlay with Miracast.

**Settings** (`settings.conf`):

| Setting | Before | After |
|---|---|---|
| `window_animation_scale` / `transition_animation_scale` / `animator_duration_scale` | 1.0 | 0.25 |
| `wifi_scan_always_enabled` | 1 | 0 |
| `screensaver_components` / `screensaver_default_component` | Google's Ambient | the launcher's clock |
| `private_dns_mode` / `private_dns_specifier` | unset | `hostname` / `p2.freedns.controld.com` (encrypted DNS with ad and tracker blocking) |

Latency measured from this TV: ControlD p2 12.6 ms, dns.google 11.2 ms and AdGuard 33.1 ms.

**App permissions** (`appops.conf`): TCL's firmware does not let installed apps start in the background. The profile
allows it for the launcher and two of its add-ons: the weather and the one that switches to the network's own DNS when
the private one goes down.

## Results

In [`results.md`](results.md): from 166 to 148 enabled packages, at the `aggressive` level with `--keep voice cast`.

> **Not a true before.** The TV already had another clean home (CleanYourTV) and ten packages disabled, Google's home
> among them. From the factory, the drop is larger.
>
> **Memory and CPU do not compare.** The measurement before had music playing and 54 hours since boot; the ones after
> were idle, half an hour after a reboot. The table shows +148 MB of available memory, −90 MB of swap and −3.7 points
> of CPU, but the reboot and the music alone could explain part of it.

## Remote buttons

With `launcherx` (Google's home) disabled, the app buttons of the remote (BT_RC833) do nothing on this firmware. The
launcher's `InputKeyService`, which `remap.conf` turns on, handles them with the `app_keys` of `launcher/config.json`:

| Button | Keycode | Opens |
|---|---|---|
| Netflix | 4062 | Netflix |
| YouTube | 190 | YouTube |
| Prime Video | 4099 | Prime Video |
| Settings | 83 | Settings |

To send one to another app: `"<keycode>:<app.package>"`. Inputs, the mic and Home work on their own, and the TCL button
is still TCL's (`com.tcl.partnercustomizer`).

## Clean home

The launcher replaces Google TV's home (`launcherx`). Its settings are in `launcher/config.json`:

- **Live TV first:** the first dock tile is the antenna (`com.tcl.tvinput/.TunerInputService/HW2`).
- **Clock** after 3 minutes idle at Home, and as the screensaver.
- **The order matters:** the first-boot wizard (`setupwraith`) claims Home when `launcherx` is missing. The engine
  disables it, so `stock-home off` goes after the engine.

## Good to know

- `com.tcl.ttvs`, `com.tcl.interactive` and `com.mediatek.backgrounddetection` stay on, unlike on other TCL sets: they
  carry the live TV panels and standby on this board. `com.tcl.ttvs` also holds the firmware updater.
- **Packages that come back:** `com.tcl.ttvs` also updates TCL's apps and enables what it updates. On a new TV it brought
  back `com.tcl.exhibit`, `com.tcl.channelplus` and `com.tcl.messagebox` about an hour after the clean-up. The clean home
  hides what was removed, so no tile shows up, but after TCL updates its apps run `check`, and the engine again if
  something is missing.
- **Ads in the Source menu:** the newer `com.tcl.suspension` adds "Apps" and "Free channels" next to the inputs. It is
  protected (it is the Source button) and clearing its data does not help: it downloads them again within seconds. Home
  and its tiles do the same job without ads.
- **A set-top box and the TV's remote:** the TV passes the arrows and OK over HDMI-CEC only if the box shows up in
  `dumpsys hdmi_control`. Even then the box decides: one operator's box acknowledged every key and ignored them all.
- By Wi-Fi, the saved network may belong to the first-boot wizard (`setupwraith`), and disabling it would delete the
  network. The engine checks it and says what to do. This TV was on a cable.
- Voice needs both `com.google.android.katniss` (the mic button) and `com.google.android.tts` (dictation inside apps):
  keep them with `--keep voice`.
- With the key helper on, holding a volume button moves one step at first; after a tap it repeats as usual.
- Android 14 calls TCL's start-up permission `AUTO_START` (`APP_AUTO_START` on Android 11); `appops.conf` grants it.
- If the TV already had a newer cleanyourtv, or one signed with another key: `stock-home on`, `launcher --remove`,
  `launcher`, `engine --action all` and `stock-home off`.
- AirPlay may not show up although it is on: the Apple key is missing (`FairplayKey status = false` in `logcat`). With
  `com.tcl.ttvs` on, open Settings > System > AirPlay and HomeKit Settings > Apple AirPlay and HomeKit once.
- Turned off, it leaves the network within seconds (`tcl_sys_network_standby_enabled = 0`, as it came): neither ADB nor
  Wake-on-LAN turns it on, only the remote.

## Use

```bash
uv run run.py detect --serial <tv-ip>            # accept the prompt on the TV
uv run run.py choose --level moderate --clean-home yes --dns yes
uv run run.py measure
uv run run.py engine --action all --dry-run      # the plan: nothing changes yet
uv run run.py launcher                           # the clean home, before the engine
uv run run.py engine --action all
uv run run.py stock-home off
uv run run.py check
```

**Undo it:**

```bash
uv run run.py stock-home on
uv run run.py engine --action rollback --all
uv run run.py launcher --remove                  # optional: uninstalls the clean home and its add-ons
```

## Credits

The package list starts from [cleanyourtv](https://github.com/Gathin23/cleanyourtv)'s G08 examples (MIT), one of them
from two TVs with this same firmware, and from the [TCL C845](../tcl-c845-mt9615/README.md) profile. The launcher is
cleanyourtv's too. See the root [CREDITS.md](../../CREDITS.md).
