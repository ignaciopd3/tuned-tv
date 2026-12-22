# Guided forms

Each block is one `AskUserQuestion` call. Leave out what this TV does not have. The first option is the default.

## Form 2: what stays

1. **Voice assistant and dictation** (Google Assistant, or Alexa on Fire OS) — *Remove* · *Keep* → `--keep voice`.
   Only with Aggressive: the other levels keep it.
2. **Screen mirroring and AirPlay** — *Remove* · *Keep* → `--keep cast`. Chromecast always stays. Only with Aggressive.
3. **The maker's app updater** — *Remove* (updates bring back what was disabled) · *Keep* → `--keep updates`. Only with
   Aggressive. If `updates` includes the firmware updater on this model, its README says so: tell the person.
4. **Private DNS** — *The profile's ad-blocking one* → `--dns yes` · *dns.google, no blocking* → `--dns dns.google` ·
   *None* → `--dns no`. If the profile has none, `--dns p2.freedns.controld.com` blocks ads. Measure it first:
   `uv run run.py adb shell ping -c 10 p2.freedns.controld.com`.

`--keep` replaces the whole list, so pass every value at once.

## Form 3: home and apps

1. **Apps on the dock** (several; up to 4 per question, so split a longer list into two) — the streaming apps in
   `apps`. The order they are picked in is the order on the dock.
2. **Catalog apps** (several) — the ones in `apps/catalog.json`, with their description → `--apps <id> …`.
3. **HDMI-CEC** — *Leave it as it is* · *The TV follows the device on HDMI*: `uv run run.py adb shell dumpsys
   hdmi_control` shows what the TV finds; then `settings put global hdmi_control_enabled 1` and
   `hdmi_control_auto_wakeup_enabled 1` and `hdmi_control_auto_device_off_enabled 1`.
4. **Terrestrial channels** — *Leave them* · *Tune and sort them* → `docs/guides/channels.md`.

## Form 4: the end

1. **Smart home** — *None* · *Smart Life / Tuya* → `docs/guides/home-automation.md` · *Home Assistant* →
   `docs/guides/home-assistant.md`.
2. **When we finish** — *Close ADB* (nothing stops working) · *Close it and leave Remote Access in the library*, so
   someone at the TV can reopen it with two OK presses.

## Remote buttons

The profile already maps the model's buttons. To change one, find its code with the real remote (the person presses it
while `uv run run.py adb shell timeout 15 getevent -l` runs; `input keyevent` skips the accessibility services and
proves nothing) and write the whole `app_keys` list, with the profile's other entries, under `launcher` in
`~/.tv-opt/devices/<profile>-<device>/answers.json`.
