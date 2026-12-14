# Xiaomi TV A 32 2025 · MiTV-MOSR4 · MediaTek MT5867 · EU

[Español](README.es.md)

| | |
|---|---|
| Model | Xiaomi TV A 32 2025: 32", HD 1366×768 (BOE panel) |
| Identifier (`MATCH_PROP`) | `ro.product.model = MiTV-MOSR4` |
| Product / device | `bigbang` / `irobot` |
| Chip | MT5867 (`ro.board.platform = mt5867`) |
| System | Google TV, Android 11 (SDK 30), build `RTM5.220609.003.1585` |
| Memory | 1.4 GB RAM, 600 MB swap: every resident app counts |
| ABI | `armeabi-v7a` (32-bit: any APK you install must have an ARMv7 build) |
| Connection | ADB over Wi-Fi, port 5555 ([Android TV guide](../../docs/guides/android-tv.md)) |
| Tested | December 2026 |

## What this profile does

**Disables about 17 packages** (`packages.remove`, plus `packages.caution` with `--include-caution`). Everything is
disabled and can be undone, except PatchWall (see below).

- **Telemetry:** Xiaomi's analytics (MiTVBiAnalytics) and usage statistics (MiTVStat), Google's "Send feedback" and
  partner attribution.
- **Ads and promos:** Xiaomi TV+ (FAST channels with ads, ~72 MB resident at idle), Xiaomi's content rows and promo
  tab on the Google TV home, the partner auto-installer and the store demo mode.
- **Unused preinstalls:** the e-manual, Play Games, Play Movies, TalkBack, Calendar sync, the one-time initializer and
  the print spooler.
- **`packages.caution`:**
  - Xiaomi's app updater (see "Drift");
  - Google Assistant (also the system's voice recognition) and Google's text-to-speech;
  - the Ambient screensaver;
  - PatchWall, which the Xiaomi TV button opens, plus a Xiaomi web service (`webcontent`);
  - the first-boot wizard (`setupwraith`, needed before changing the home screen);
  - Miracast, YouTube Music and the USB music and photo apps.
  - Lines with `# KEEP` stay: the firmware updaters, Xiaomi's standby service (`overseaservice`, see "Good to know") and Chromecast.
- **Always kept** (`lib/protected.list`): live TV and the CI module, MediaTek's inputs and TV service, Xiaomi's TV
  service, picture and sound settings, the quick-settings panel, Bluetooth remote pairing and the factory menu.

**Why PatchWall (`com.mitv.tvhome.atv`) is uninstalled for the user instead of disabled:** it is a system app that
Xiaomi's updater updates, and updating a system app enables it again. Disabled, it came back after the first reboot.
It returns with `cmd package install-existing com.mitv.tvhome.atv`.

**Settings** (`settings.conf`): animations at half duration (1.0 from the factory). The launcher's clock screensaver
and the ad-blocking private DNS are left commented out, with the latency measured from this TV: ControlD p2 17.2 ms,
dns.google 16.9 ms and AdGuard 46.1 ms.

**The system log is already quiet** (16 lines in 10 s at idle), so `props.conf` has no lines.

## Results

In [`results.md`](results.md): with the profile, the optional packages and the clean home screen, swap in use drops
from 408 MB to 83 MB (−326 MB) and available memory rises from 520 MB to 690 MB (+170 MB). With 1.4 GB of RAM, the full
swap was what made the TV stutter. The before measurement is from a TV that had been on for 24 hours and the after one
from just after a reboot.

A load average around 50 is not a problem: those are MediaTek driver threads waiting without using CPU, as on the TCL
C845.

## Remote buttons

The Bluetooth remote ("Xiaomi RC") sends:

| Button | HID scan | Android keycode | Stock |
|---|---|---|---|
| Xiaomi TV | `000c0196` (`KEY_WWW`) | 192 | `launcherx` opens PatchWall |

Without `launcherx`, nothing answers keycode 192. With this repo's launcher and its key services on, `app_keys` sends
it to the app you want: `"192:<app.package>"`. Tested with the real remote: it opens the app from Home. A key
simulated with `adb shell input keyevent` does not go through the accessibility services, so it cannot test this.

## Clean home screen

The launcher replaces the Google TV home (`launcherx`) completely. Its settings live in `launcher/config.json`:

- **Live TV first:** the first dock tile is the antenna (`com.mediatek.tvinput/.tuner.TunerInputService/HW0`). It
  opens the TV even when the last source was an HDMI. HDMI 1 is `HW4` and HDMI 2 is `HW5`.
- **The key services:** `InputKeyService` and `HomeKeyService` are turned on by hand the first time (cleanyourtv's
  script used to do it):
  ```bash
  adb shell settings put secure enabled_accessibility_services com.gathin.tvhome/com.gathin.tvhome.InputKeyService:com.gathin.tvhome/com.gathin.tvhome.HomeKeyService
  adb shell settings put secure accessibility_enabled 1
  ```
  With `restore_key_services`, `run.py launcher` puts them back after a force stop.
- **The order:** `run.py launcher` (on the first install, the stock home in front is accepted), then `setupwraith`
  with `launcherx` still enabled, and `launcherx` last. Disabling `launcherx` hands Home to the launcher;
  `cmd package set-home-activity` alone is not enough while `launcherx` is enabled.
- **A tile for a device on HDMI** (the pay-TV set-top box, say): `launch_actions`
  `"<package>=input:com.mediatek.tvinput/.hdmi.HDMIInputService/HW4"` on an app nobody uses (here, the USB explorer
  `com.xiaomi.mitv.mediaexplorer`), with `app_banners` `banner_hdmi_glass` (patch 0043) and its name in `app_labels`.
- **Turning the box on to switch to its HDMI** would need CEC (`hdmi_control_auto_wakeup_enabled 1`, commented out in
  `settings.conf`) and a box that answers it. Not working here: the Movistar+ box never answered the TV's CEC polls,
  and in standby it keeps the HDMI signal up, so the TV cannot tell when it turns on.
- **Weather:** the city is chosen once inside the add-on (Open-Meteo, no account).

**Back to the Google home:**

```bash
adb shell pm enable com.google.android.apps.tv.launcherx
adb shell pm enable com.google.android.tungsten.setupwraith
adb shell cmd package set-home-activity --user 0 com.google.android.apps.tv.launcherx/.home.HomeActivity
```

## Good to know

- **Drift:** while Xiaomi's app updater stays enabled, whatever it updates comes back enabled. Run `--action debloat`
  again, or remove `com.xiaomi.mitv.updateservice` too (packages.caution). The firmware still updates through
  `com.mitv.upgrader`.
- **The white light under the logo:** `com.mitv.overseaservice` runs standby. With it, the light blinks once when the TV goes off and stays off, and goes out again after power-on. Disabled, the light stays on with the TV off and even after turning it back on. The settings have no switch for it on this model (`vendor.mitv.standbylight` is fixed by the factory). Check after enabling it again that its service runs: `dumpsys activity services com.mitv.overseaservice`.
- **Off is not the same as off:** a short press of the power button puts the TV to standby, and the Bluetooth remote turns it back on. Holding the button and choosing Power off shuts it down completely (`shutdown,userrequested` in `persist.sys.boot.reason.history`), and from there the Bluetooth remote cannot wake it: the firmware has no remote stored for that (`vendor.mitv.factory.wake_up_rc` is empty).
- **Cold boot** takes about 50 s, straight to the clean home, and everything stays (packages, settings, key services,
  private DNS).
- **Wi-Fi:** saved hidden networks make the TV probe for them all the time. If old networks are listed under
  Settings → Network, forget them.

## Usage

```bash
export TV_SERIAL=<tv-ip>:5555
uv run run.py measure --profile xiaomi-mitv-mosr4-mt5867
uv run run.py engine --profile xiaomi-mitv-mosr4-mt5867 --action all --dry-run
uv run run.py engine --profile xiaomi-mitv-mosr4-mt5867 --action all
uv run run.py launcher --profile xiaomi-mitv-mosr4-mt5867        # optional: the clean home screen
uv run run.py engine --profile xiaomi-mitv-mosr4-mt5867 --action rollback --all   # back to stock
```
