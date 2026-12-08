# Play your PC games on the TV

[Español](pc-games.es.md) · [Back to the README](../../README.md)

**Works with** any TV or device that has Moonlight: Android TV and Google TV, Fire TV, LG webOS, Samsung Tizen,
Apple TV, phones and tablets, another computer, Steam Deck, Xbox… The [table](#2-the-tv-or-device-moonlight) says
where to get it on each one.

**Status:** ✅ tested on a TCL C845 (Android TV 11) with a Windows 11 PC and an NVIDIA graphics card: 1440p at 60
frames per second, both on 5 GHz Wi-Fi. For the other devices, this guide collects what each project publishes;
they have not been tested here.

## How it works

The game runs on the PC. [Sunshine](https://github.com/LizardByte/Sunshine) captures picture and sound, compresses
them with the graphics card and sends them over your home network. [Moonlight](https://moonlight-stream.org), on the
TV, shows them and sends back to the PC what you do with the controller. No video cable, no accounts and no cloud:
nothing leaves your home.

Both are free software (GPLv3), installed from their official sites. Tuned TV neither bundles nor modifies them: it
adds this guide and four small tools in [`tools/`](../../tools) to download what has to be installed, for the game
tiles, for the PC monitors and for measuring.

## What you need

- **A PC with an NVIDIA, AMD or Intel graphics card** that can compress video (nearly all from the last ten years).
  Windows, Linux or macOS; the tools in `tools/` are for Windows.
- **A decent home network.** What helps most is plugging the PC into the router with a cable. The TV, on 5 GHz Wi-Fi
  or on a cable; on many TVs the network port is 100 Mbps and Wi-Fi is faster.
- **A controller.** Paired with the PC if it is nearby, or with the TV.

**Everything that has to be installed, in one go.** There are two programs: Sunshine on the PC and Moonlight on the
TV. This command downloads the latest official version of both, for each kind of device, to `.tv-opt\pc-games` in
your home folder:

```powershell
uv run python tools/pc_games_setup.py all
```

It brings Sunshine for Windows and Moonlight for Android TV and Fire TV, LG, Samsung and another Windows PC. Each file
comes from the official project on GitHub and is checked against the fingerprint GitHub publishes; if it does not
match, it is not kept. On Apple, Xbox and the rest, Moonlight is installed from their store. Steps 1 and 2 say how to
install each one.

## 1. The PC: Sunshine

1. Install it. On Windows:

   ```powershell
   winget install LizardByte.Sunshine
   ```

   Or open the installer the command above downloaded. On Linux and macOS, from its
   [documentation](https://docs.lizardbyte.dev/projects/sunshine).
2. Open `https://localhost:47990` in the PC's browser (it warns about the certificate: it is your own) and create a
   user and a password. They are only for that page.

On Windows it runs as a service: it starts with the PC and there is nothing to open before playing. Idle, it takes
about 100 MB of memory and does not use the graphics card's encoder.

## 2. The TV or device: Moonlight

| Device | Where to get it | Notes |
|---|---|---|
| **Android TV / Google TV** (TCL, Sony, Xiaomi, Philips, Chromecast, Shield…) | [Google Play](https://play.google.com/store/apps/details?id=com.limelight): "Moonlight Game Streaming" | With no store, over ADB ([how to connect](android-tv.md)): `uv run python tools/pc_games_setup.py --install android` downloads the [official APK](https://github.com/moonlight-stream/moonlight-android/releases) and installs it once the TV is on its home screen |
| **Fire TV** (Stick, Cube, Fire TV sets) | [Amazon Appstore](https://www.amazon.com/gp/product/B00JK4MFN2) | The same app as on Android |
| **LG webOS** | [Moonlight TV](https://github.com/mariotaku/moonlight-tv), a community port | Not in LG's store. With [Developer Mode](lg-webos.md#2-turn-on-developer-mode) and [webOS Dev Manager](https://github.com/webosbrew/dev-manager-desktop). Developer Mode expires and has to be renewed |
| **Samsung Tizen** | [Moonlight Tizen](https://github.com/brightcraft/moonlight-tizen), a community port | Not in Samsung's store. TVs from 2020 on (Tizen 5.5); for 2019 sets there is [another build](https://github.com/WMP/moonlight-tizen50). Follow its [installation guide](https://github.com/brightcraft/moonlight-tizen/wiki/Installation-Guide); Developer Mode is turned on [like this](samsung-tizen.md#2-turn-on-developer-mode). Its author says active maintenance is ending |
| **Apple TV, iPhone, iPad** | [App Store](https://apps.apple.com/us/app/moonlight-game-streaming/id1000551566) | |
| **Android phone or tablet** | Google Play or [F-Droid](https://f-droid.org/packages/com.limelight) | |
| **Windows, macOS, Linux, Steam Deck, Raspberry Pi 4 and 5** | [Moonlight for PC](https://github.com/moonlight-stream/moonlight-qt/releases) | On Linux and Steam Deck, also on [Flathub](https://flathub.org/apps/details/com.moonlight_stream.Moonlight) |
| **Chromebook** | [Chrome Web Store](https://chrome.google.com/webstore/detail/moonlight-game-streaming/gemamigbbenahjlfnmlfdjhdnkpbkfjj) | |
| **Xbox One, Xbox Series** | [Microsoft Store](https://apps.microsoft.com/store/detail/moonlight-uwp/9MW1BS08ZBTH): "Moonlight UWP", a community port | |
| **PS Vita, Nintendo Switch, Wii U** | Homebrew ports, linked from [moonlight-stream.org](https://moonlight-stream.org) | They need a modified console |

**Roku, Hisense VIDAA and TVs with none of these:** there is no Moonlight for them. The simplest way is a Fire TV
Stick or a Chromecast with Google TV on an HDMI port, and then the row above.

## 3. Pair (only once)

1. Open Moonlight. The PC shows up by itself if both are on the same network; if not, add it by its IP address.
2. Choose the PC: Moonlight shows a four-digit PIN.
3. On the PC, `https://localhost:47990` → **PIN** tab: type the PIN and a name for the device.

> **Trap with a TV remote** (Moonlight 12.2 for Android): the PIN window opens with the focus on "OK", and pressing
> OK closes it without cancelling the pairing. Sunshine keeps that request for 5 minutes and rejects any other from
> the same device, so every retry closes by itself. Way out: close Moonlight, wait 5 minutes, press OK just once on
> the PC and touch nothing else until you have typed the PIN on the PC.

## 4. Settings that matter

In Moonlight's settings:

- **Resolution and frame rate.** The default is 720p and it looks blurry. Raise it to 1080p, 1440p or 4K, at 60.
- **Bitrate.** Higher means a better picture and more demand on the network. As a reference, 40 Mbps for 1440p at 60.
- **Codec.** HEVC (H.265) if the device supports it; AV1 only if the PC's graphics card can encode it. HDR, if both
  the TV and the PC have it.

Worth knowing:

- **The ceiling is usually 60 frames.** Many TVs only give their apps 60 Hz, even if the panel reaches 120 or 144
  over HDMI.
- **Sunshine streams the PC's display.** For real 4K, that display has to be 4K; otherwise it is only upscaled.
- **Cap the game at 60.** With the graphics card at 99%, the game takes room away from the encoder. Measured: from
  59.6 down to about 55 frames per second.

## 5. One tile per game

Without this, Moonlight only shows "Desktop" and "Steam Big Picture". With it, one tile with its cover art per game:
pick it with the TV remote and it starts.

```powershell
uv run python tools/sunshine_apps.py
```

It finds your Steam and Epic games, downloads the cover art and writes the list to `.tv-opt\sunshine` in your home
folder. It does not touch Sunshine. For games from anywhere else, give it a list (`--extra games.json`):

```json
[
  {"name": "Outer Wilds", "exe": "D:\\Games\\Outer Wilds\\OuterWilds.exe", "steam": 753640}
]
```

`steam` is optional: it is the game's number in the Steam store and is only used for the cover art.

To install it, in a **PowerShell window opened as administrator**:

```powershell
$cfg = "$env:ProgramFiles\Sunshine\config"
if (-not (Test-Path "$cfg\apps.json.original")) { Copy-Item "$cfg\apps.json" "$cfg\apps.json.original" }
Copy-Item "$HOME\.tv-opt\sunshine\apps.json" "$cfg\apps.json" -Force
Restart-Service SunshineService
```

The previous list is kept as `apps.json.original`. If you would rather do it by hand, add them one by one at
`https://localhost:47990` → **Applications**.

> **Trap:** a game set to "Run as administrator" does not start from Sunshine (error 740 in its log and, on the TV,
> a connection error). Its tile needs `"elevated": true`. The tool reads this from the Windows registry and sets it
> by itself; by hand, it is the tile's elevated option.

## 6. The controller

- **Paired with the TV or device:** the simplest, with nothing else to install. Moonlight passes it to the PC and
  Sunshine presents it to the game as an Xbox 360 controller or a DualShock 4, depending on what it is.
- **Paired with the PC** (Bluetooth or cable), if the PC is near where you play: the least delay.
- Many games stop listening to the controller when their window loses focus on the PC.

**PlayStation controllers (DualSense, DualShock 4) paired with the PC.** Windows does not present them as an ordinary
controller and, over Bluetooth, many games do not see them. From simplest to most involved:

1. **Steam games: Steam Input.** It comes with Steam and is free: in Settings → Controller, turn on Steam Input for
   PlayStation controllers. A game from elsewhere gets it too if you add it to Steam as a "non-Steam game".
2. **Games that are not on Steam: [DS4Windows](https://github.com/schmaldeo/DS4Windows).** Free. The PC sees an Xbox
   controller or a DualShock 4 that every game understands. It works, but it is no longer updated: the original
   version (3.3.3) and its continuation (3.9.9) are archived.
3. **Adaptive triggers and fine haptics of the DualSense:** [DSX](https://store.steampowered.com/app/1812620/DSX/),
   paid. Only if you miss them.
4. **Over a USB cable,** many recent games recognise the DualSense with nothing else.

## 7. Turn the PC monitors off while playing on the TV

So the monitors are not on with nobody in front of them. [`tools/pc_monitors.py`](../../tools/pc_monitors.py) sends
them the power command over their own cable (DDC/CI). Windows still believes they are on, so the stream is not cut
and nothing changes in the display configuration. No drivers and no administrator rights.

```powershell
uv run python tools/pc_monitors.py status    # which monitors answer
uv run python tools/pc_monitors.py toggle    # off; once more, on
```

If a monitor does not answer in `status`, check whether **DDC/CI** is turned off in its menu. Turning two monitors
off takes 1.4 s.

**With a key.** A shortcut with a keyboard hotkey, from the repo folder:

```powershell
$repo = (Get-Location).Path
$lnk = (New-Object -ComObject WScript.Shell).CreateShortcut("$([Environment]::GetFolderPath('Desktop'))\Monitors.lnk")
$lnk.TargetPath = "$repo\.venv\Scripts\pythonw.exe"
$lnk.Arguments = "`"$repo\tools\pc_monitors.py`" toggle"
$lnk.Hotkey = "CTRL+ALT+F12"
$lnk.Save()
```

If the key does nothing, another program already owns it: pick another.

**With a controller button.** `pad` does the same as `toggle`, but it only turns the monitors off while a device is
connected to Sunshine. That way the button turns nothing off when you are playing at the PC. Turning on always works.
In DS4Windows: edit the profile → **Special Actions** → new **Launch Program** action, with the button you want (on
the DualSense, the mute button works well), the program `…\.venv\Scripts\pythonw.exe` and the arguments
`"…\tools\pc_monitors.py" pad`. Then tick the action in the profile.

Worth knowing:

- Turning them on with a game running makes some monitors reconnect, and the TV loses a few seconds of picture; the
  game may end up behind another window. Better to turn them off and on before you start or when you finish.
- The controller-button trigger is set up but not yet tested with the controller in hand; the `pad` command is.

## 8. Measure

With a game running on an Android TV (Android TV, Google TV or Fire TV) and
[debugging turned on](android-tv.md):

```bash
export TV_SERIAL=<tv-ip>:5555
uv run python tools/stream_fps.py 60
```

It counts the frames the TV really presents, how many arrive late and, with an NVIDIA card, how hard the graphics
card and its encoder are working. Read-only. If the average drops below 60 with the graphics card maxed out, cap the
game at 60; if it drops with the card at ease, lower the bitrate or improve the network.

On the TCL C845, 10 minutes of a demanding game at 1440p and 60: 93% of the frames on time, 6.9% repeated once and
0.1% with a longer gap.

## Day to day

1. Turn the PC on. Sunshine starts by itself.
2. Open Moonlight on the TV and choose the game.
3. To stop: on Android, **Back** on the TV remote cuts the picture, but the game stays open on the PC. To close it
   from the TV, press OK on its tile → **Quit session**.

## Limits

- **One PC is one desktop.** Whoever plays on the TV takes over the PC: the game needs the main display and the
  focus. Two people at once, one at the PC and one on the TV, need another machine.
- **The PC has to be on** and not asleep.
- **Away from home** also works, but it needs open ports on the router or a VPN. This guide does not cover it.

## Undo

- Tiles: copy `apps.json.original` over `apps.json` in Sunshine's folder and restart the service.
- PC: `winget uninstall LizardByte.Sunshine`. TV: uninstall Moonlight like any app.
- Monitors: delete the shortcut and the DS4Windows action.
- Downloaded installers: delete the `.tv-opt\pc-games` folder.

## Credits

[Sunshine](https://github.com/LizardByte/Sunshine) (LizardByte) and [Moonlight](https://moonlight-stream.org), with
its community ports for [webOS](https://github.com/mariotaku/moonlight-tv),
[Tizen](https://github.com/brightcraft/moonlight-tizen) and
[Xbox](https://github.com/TheElixZammuto/moonlight-xbox). Tuned TV copies no code from any of them.
