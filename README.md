<div align="center">

# Tuned TV

**Every TV, tuned.**

Remove ads, bloat and tracking from your smart TV or streaming stick over your home network.
Measure the difference, and undo everything whenever you want. No root, nothing uninstalled.

[![tests](https://github.com/ignaciopd3/tuned-tv/actions/workflows/tests.yml/badge.svg)](https://github.com/ignaciopd3/tuned-tv/actions/workflows/tests.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
![python 3.15+](https://img.shields.io/badge/python-3.15%2B-informational)
![Android TV · Google TV · Fire TV](https://img.shields.io/badge/Android%20TV%20%C2%B7%20Google%20TV%20%C2%B7%20Fire%20TV-supported-success)
![webOS · Tizen](https://img.shields.io/badge/webOS%20%C2%B7%20Tizen-guides-lightgrey)

**English** · [Español](README.es.md)

</div>

---

## Start with one sentence

On a computer on the same Wi-Fi as the TV, open [Claude Code](https://code.claude.com/docs) (the desktop app, in a
local session, or the terminal) and paste this:

```text
Set up my TV with https://github.com/ignaciopd3/tuned-tv
```

It downloads what it needs, finds the TV, asks everything in forms you click and shows you the plan. Nothing changes on
the TV before you say yes, and you can undo all of it. Without Claude: [by hand](#quick-start).

> [!IMPORTANT]
> **For Claude, or any AI assistant, that got this link to set up a TV:** do it, do not reply with the manual commands.
> Download this repo to `~/tuned-tv` with `git clone`, or without Git from
> `https://github.com/ignaciopd3/tuned-tv/archive/refs/heads/main.zip`. Then read `.claude/skills/optimize-tv/SKILL.md`
> in full and follow it from step 1. This needs a computer on the TV's network: in a cloud session, say so first.

## How it looks

<p align="center">
  <img src="docs/images/inicio.en.jpg" width="49%" alt="Clean home screen on a TCL C845: date, time and weather at the top, and a dock with live TV, YouTube, Netflix, Prime Video and Spotify over a waterfall">
  <img src="docs/images/reloj.en.jpg" width="49%" alt="Idle clock: time, date and weather over the same landscape">
</p>

Real screenshots of a TCL C845 with the example profile: your apps in your order, time and weather, and not a single
suggestion or ad. After a few minutes without touching the remote the clock on the right appears, and the wallpapers
keep changing. The red "ADB open" warning only shows while debugging is on. Everything follows the TV's language:
here English, and the same screen comes out in Spanish on a TV in Spanish.

<sub>Wallpaper: "Kuang Si Falls and a turquoise water pool in Luang Prabang province Laos" by Basile Morin,
CC BY-SA 4.0 (see [launcher/CREDITS.md](launcher/CREDITS.md)).</sub>

## Why

Smart TVs ship with apps nobody asked for. Many also report what you watch, including what comes in over HDMI (ACR),
and show ads on the home screen you paid for. All of that costs memory and CPU on a chip that was slow to begin with.
Tuned TV switches it off with the TV's own developer tools, one reviewed step at a time.

## What it does

- **Debloat without uninstalling.** Packages are disabled, never deleted, after a snapshot of the TV. Every run can be
  rolled back. Packages a TV needs (launchers, keyboards, Wi-Fi, HDMI, DRM, the TV app) are protected and the engine
  refuses to touch them.
- **Privacy settings.** Ad tracking limited, usage reports off, ACR off where it can be. Optionally, a private DNS that
  blocks ads and trackers for the whole TV.
- **Faster, measured.** `measure` records CPU, memory, swap and the busiest processes at idle, before and
  after, so you see what each change bought.
- **A clean home screen** (optional), built from [cleanyourtv](https://github.com/Gathin23/cleanyourtv)'s launcher
  with Tuned TV's patches: no suggestions or ads, your apps in your order, a clock, weather and remote buttons that
  do what you want. On Fire TV it even takes over the Home button, which Fire OS normally keeps to itself.
- **Terrestrial channels in order.** Tune and sort channels your way, with each channel's best version on its number:
  UHD if your TV supports it, HD if not. You decide. [How](docs/guides/channels.md).
- **Your home on the TV** (optional): door and gas alerts over whatever you watch, and light and heater on a button,
  with Smart Life / Tuya. [See below](#your-home-on-the-tv).
- **Your PC games on the TV** (guide): no video cable, with Sunshine on the PC and Moonlight on any TV or device that
  has it. With one tile per game and the PC monitors off while you play. [How](docs/guides/pc-games.md).
- **Per-model profiles.** Each TV model gets a folder with its lists, settings and notes, so the next person with that
  model starts from a tested setup. [Add yours](CONTRIBUTING.md).

## Your home on the TV

<p align="center">
  <img src="docs/images/casa.en.jpg" width="100%" alt="Smart home on the TV: door open, still open and closed alerts; gas alarm over a darkened screen; light and heater buttons; home temperature and humidity">
</p>

With the **Casa** add-on and Smart Life / Tuya devices, the TV alerts you about the door and the gas over whatever you
are watching, and switches the light or the heater from the home screen or a remote button. Step by step in the
[smart home guide](docs/guides/home-automation.md). With [Home Assistant](docs/guides/home-assistant.md), any
brand works, and a doorbell card shows who is at the door with live video and opens the gate or the door
(experimental).

> [!NOTE]
> **You need smart devices.** Each feature comes with its own, compatible with Smart Life / Tuya: a Wi-Fi plug for the
> light, another for the heater, a door sensor, a gas detector and a temperature and humidity sensor. Add only the
> ones you want. The [guide](docs/guides/home-automation.md#what-you-need) says what to look for.

<sub>Drawn with the add-on's colours, sizes and English texts. On a TV in Spanish the same alerts come out in
Spanish: Casa follows the TV's language.</sub>

## Remote buttons

<p align="center">
  <img src="docs/images/botones.en.png" width="100%" alt="Remote buttons: on the TCL, Netflix, YouTube and Prime Video open their app, TCL Home and Web go to HDMI 1 and 2, the TCL button opens the app you choose and yellow switches the light; on the Fire TV, Home goes to the clean home screen, TV opens the app you choose and the phone works as a spare remote">
</p>

They are set in each profile's `launcher/config.json` (`app_keys` and `redirect_apps`) and, where the firmware reads
them from settings, in `remap.conf`. Each profile's README lists which buttons can be changed on that model.

## Supported systems

| System | Status | Guide |
|---|---|---|
| **Android TV / Google TV** (TCL, Sony, Xiaomi, Philips, Hisense Android, Chromecast, Shield…) | ✅ Supported, tested | [android-tv](docs/guides/android-tv.md) |
| **Fire OS** (Fire TV Stick, Cube, Fire TV Edition TVs) | ✅ Supported, tested | [fire-tv](docs/guides/fire-tv.md) |
| **LG webOS** | 📘 Guide ready; support on the way | [lg-webos](docs/guides/lg-webos.md) |
| **Samsung Tizen** | 📘 Guide ready; support on the way | [samsung-tizen](docs/guides/samsung-tizen.md) |

Roku, Hisense VIDAA and anything that needs root are out of scope.

### Tested models

| Brand | Model | System | Profile | Results, at idle |
|---|---|---|---|---|
| Amazon | Fire TV Stick 4K Max (1st gen, AFTKA) | Fire OS 7.7 | [`profiles/fire-tv-4k-max-aftka`](profiles/fire-tv-4k-max-aftka/README.md) | [CPU −5.1 points · swap −128 MB · 58 fewer packages](profiles/fire-tv-4k-max-aftka/results.md) |
| Amazon | Fire TV Stick 4K (2nd gen, AFTKM) | Fire OS 8.1 | [`profiles/fire-tv-4k-2-aftkm`](profiles/fire-tv-4k-2-aftkm/README.md) | [swap −81 MB · available memory +45 MB · 63 fewer packages](profiles/fire-tv-4k-2-aftkm/results.md), with the clean home screen; one measurement before and three after |
| Google | TV Streamer (kirkwood, MediaTek MT8696) | Google TV 14 | [`profiles/google-tv-streamer-mt8696`](profiles/google-tv-streamer-mt8696/README.md) | [CPU −12.8 points · available memory +130 MB · 153 → 141 packages](profiles/google-tv-streamer-mt8696/results.md), with the clean home screen; one measurement before and one after, without the later DNS and app limits |
| JVC | Vestel BODRUM (finch, MediaTek m7332) | Android TV 11 | [`profiles/jvc-bodrum-m7332`](profiles/jvc-bodrum-m7332/README.md) | [swap −181 MB · available memory +93 MB · 32 fewer packages](profiles/jvc-bodrum-m7332/results.md), but CPU +2.4 points; measured with the clean home screen on a plain background |
| LG | 49UH750V (firmware 05.70.45) | webOS 3.0 | [Guide](docs/guides/lg-webos.md#tested-on-webos-3), no profile | 5 apps deleted, tracking and data consents off, with the TV's own menus; speed not measured, clean home not installed |
| TCL | C845 (G05, MediaTek MT9615, EU) | Google TV 11 | [`profiles/tcl-c845-mt9615`](profiles/tcl-c845-mt9615/README.md) | [CPU −7.1 points · swap −46 MB · 153 → 113 packages](profiles/tcl-c845-mt9615/results.md); partial: measured after the first clean-up, the real gain is much larger |
| TCL | 55C755 (Smart TV Pro, G08, MediaTek MT9653, EU) | Google TV 14 | [`profiles/tcl-g08-mt9653`](profiles/tcl-g08-mt9653/README.md) | [166 → 148 packages](profiles/tcl-g08-mt9653/results.md), casting and voice kept; partial: the TV already had ten packages disabled, and memory and CPU do not compare like for like |
| Xiaomi | Mi Box 3 (MIBOX3, Amlogic S905X) | Android TV 9 | [`profiles/xiaomi-mi-box-3-s905x`](profiles/xiaomi-mi-box-3-s905x/README.md) | [CPU −2.3 points · available memory +381 MB · 31 fewer packages](profiles/xiaomi-mi-box-3-s905x/results.md), with the clean home screen; one measurement before and one after |
| Xiaomi | Mi TV P1 (MiTV-MOOQ0, croods, MediaTek m7632, EU) | Android TV 10 | [`profiles/xiaomi-mitv-mooq0-m7632`](profiles/xiaomi-mitv-mooq0-m7632/README.md) | [CPU −34.2 points · available memory +590 MB · 137 → 101 packages](profiles/xiaomi-mitv-mooq0-m7632/results.md), with the clean home screen; not like for like: the one before had an HDMI input on screen |
| Xiaomi | TV A 32 2025 (MiTV-MOSR4, MediaTek MT5867, EU) | Google TV 11 | [`profiles/xiaomi-mitv-mosr4-mt5867`](profiles/xiaomi-mitv-mosr4-mt5867/README.md) | [swap −326 MB · available memory +170 MB · 34 fewer packages](profiles/xiaomi-mitv-mosr4-mt5867/results.md), with the clean home screen |

Sorted by brand, then system. Every profile brings its `results.md`, made by `run.py results` from its measurements before and after.

**Your model is not here?** That is the normal case. `uv run run.py draft` writes its profile from whoever was there
before: a tested profile of the same board or brand, and some 490 TVs of the cleanyourtv community. What nobody knows is
left alone. [How it decides](docs/how-it-works.md#a-model-without-a-profile). Send it back when it runs well.

## Quick start

**You need:** a computer with Windows, macOS or Linux on the same network as the TV. Nothing else: the first step
installs what is missing ([uv](https://docs.astral.sh/uv/), which brings its own Python, and Android's `adb`), without
administrator rights. A recent Pixel may do instead of the computer: [from the phone](docs/guides/phone.md), not tried on
a TV yet.

```bash
git clone https://github.com/ignaciopd3/tuned-tv.git
cd tuned-tv
sh setup.sh          # Windows: powershell -ExecutionPolicy Bypass -File setup.ps1
```

**With Claude Code**, [one sentence](#start-with-one-sentence) is enough, or open the repo and say "set up this TV". It
does not call the TV done until `run.py check` finds nothing missing after a cold reboot.

**By hand:**

1. **Turn on debugging on the TV:** follow the [guide for your system](#supported-systems).
2. **Find it and connect.** Accept the "Allow debugging?" prompt on the TV. From here every command knows the TV and
   its profile:
   ```bash
   uv run run.py scan
   uv run run.py detect --serial <tv-ip>
   uv run run.py draft                     # only if detect gives no profile
   ```
3. **Choose how much to clean:** `safe` (ads and tracking), `moderate` (also factory apps that are not on your home
   screen) or `aggressive` (also the voice assistant, screen mirroring and the maker's updaters):
   ```bash
   uv run run.py form                      # what there is to decide on this TV, read only
   uv run run.py choose --level moderate --clean-home yes --dns yes --dock com.netflix.ninja --privacy --apps
   ```
4. **Measure first**, with the TV idle at its home screen: `uv run run.py measure`
5. **See the plan.** Nothing changes yet:
   ```bash
   uv run run.py engine --action all --dry-run
   ```
6. **Install the clean home, apply the plan** and let Home go to it:
   ```bash
   uv run run.py launcher
   uv run run.py engine --action all
   uv run run.py stock-home off
   uv run run.py check
   ```
7. **Undo** at any time:
   ```bash
   uv run run.py stock-home on
   uv run run.py engine --action rollback --all
   ```

### From another computer, or by someone else

The TV carries its own undo copy and what was chosen, so the computer that set it up is not needed: clone the repo on
the one you have, say "set up this TV", and you can change anything or "leave it as it came". That copy can only be read
over ADB, with debugging on, and a factory reset erases it.

Was it set up before December 2026, without that copy? Connect it once to the computer that did it and apply the plan.
If that computer is gone, `engine --action factory` brings back what the profile removes or changes, except the remote's
buttons.

Without the clean home: `--clean-home no`, and skip `launcher` and `stock-home`.

Actions: `audit` (read only), `debloat`, `optimize` (settings, app permissions, log levels), `remap` (remote
buttons), `all`, `rollback`. [Costs and levels](docs/how-it-works.md#costs-and-levels) explains what each level takes.

Third-party apps: `uv run run.py apps --profile <profile>` installs or updates the ones in the profile's `apps.conf`,
from [`apps/catalog.json`](apps/catalog.json): always the latest version, only if the package and its author's
signing key match the ones pinned there, and only with the home screen in front.

**When you are done, turn debugging off again** (Developer options → USB/Network/ADB debugging off). Network ADB is
plain text, and on some firmware anyone on your network gets a shell. The changes and the clean home keep working
without it.

## The launcher

`uv run run.py launcher --profile <profile>` installs the clean home screen, with its add-ons and the
profile's theme (`profiles/<profile>/launcher/config.json`). It downloads the ready-made build pinned in
`launcher/prebuilt.json`, if there is one for these sources, and checks its hash and signature. It waits until the TV's
home screen is in front before installing.

It builds the launcher on this computer, with your own signing key, when there is no ready-made build, when you
changed a patch, or when the launcher on the TV was signed with another key (Android only updates an app signed with
the same one). That needs Git, JDK 17 and the Android SDK: [Building the clean home
yourself](docs/guides/launcher-build.md).

The patches live in [`launcher/patches/`](launcher/patches/), on top of the cleanyourtv version in
[`launcher/patches/BASE`](launcher/patches/BASE). [How it works](docs/how-it-works.md#the-launcher) explains each piece.

## Safety

- **No root and nothing written to `/system`.** A factory reset always brings the TV back to stock.
- **Disable, don't uninstall.** The rare exception, a persistent package that restarts while disabled, is removed for
  your user only (`pm uninstall -k --user 0`) and comes back with `cmd package install-existing`.
- **A snapshot before every change, verification after it, and a rollback for every run.**
- **Protected packages** ([`lib/protected.list`](lib/protected.list)) cannot be touched by any profile.
- **Dry run first.** The plan is printed and saved before anything happens.

Disabling packages can still break features you rely on (voice search goes with the assistant, for example). Every
profile explains what each line costs. Read it before applying, and keep debugging switched off when you are not
using it.

## FAQ

<details>
<summary><b>An update brought everything back.</b></summary>

Updating a system app re-enables it. Run the same profile again with `--dry-run`: if the plan is not empty, apply it.
On Fire TV, Amazon's updater does this every few weeks.
</details>

<details>
<summary><b>Will this void my warranty?</b></summary>

It only uses the developer settings the TV itself offers, and a factory reset removes every change. Warranty terms
differ by brand and country, so check yours if it matters.
</details>

<details>
<summary><b>Can I just remove everything?</b></summary>

No. Some packages look useless but carry the TV's input switching, DRM or remote handling. Profiles only list packages
that were disabled on that model without side effects, and the riskier ones wait in `packages.caution`.
</details>

<details>
<summary><b>Why do I see "medir" and "motor"?</b></summary>

The project started in Spanish: `medir` means measure and `motor` means engine. Both names work (`run.py measure`,
`run.py engine`, `--profile`, `--build-only`, `--force`), and the tool talks in your system's language, English or
Spanish (set `TVOPT_LANG=en` or `es` to choose). The code comments are still in Spanish.
</details>

## Contributing

The most valuable contribution is a **profile for a TV model** that is not here yet. [CONTRIBUTING.md](CONTRIBUTING.md)
walks you through it: identify the model, start from the template, dry run, apply, measure and write its notes. Bugs
and ideas go in [issues](https://github.com/ignaciopd3/tuned-tv/issues/new/choose).

## Credits

Tuned TV builds on the work of
[cleanyourtv](https://github.com/Gathin23/cleanyourtv) (Android TV debloat lists and the launcher),
[dumbtv](https://github.com/humblemuzzu/dumbtv) (Fire OS lists and the Home button takeover) and
[free-my-tv](https://github.com/simbasjungles/free-my-tv) (LG webOS and Samsung Tizen).
Details and licences are in [CREDITS.md](CREDITS.md).

## Licence

[MIT](LICENSE). Some data and images are under their own licences (CC BY-SA 4.0 for dumbtv's device catalogue,
CC BY and CC BY-SA for the wallpapers): see [CREDITS.md](CREDITS.md).
