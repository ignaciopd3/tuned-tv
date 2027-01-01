# The questions

`run.py form --json` says which ones this TV needs (`ask`); leave out the rest. Say the state it gives in the question
or the option ("now: on"). Names, not packages: Netflix, not `com.netflix.ninja`. Three calls at most:

## Call 1: how far

| `ask` | Question and options (the first is the recommended one) | Saved with |
|---|---|---|
| `level` | **Clean-up**, with its number of packages on this TV: *Moderate*: ads, tracking and factory apps off the home screen · *Safe*: only ads, tracking and what nobody misses · *Aggressive*: also the voice assistant, AirPlay, screen mirroring and the maker's updaters | `--level` |
| `clean_home` | **Clean home screen** instead of the stock one: *Yes* · *No*. `now` true: it is already there | `--clean-home yes` or `no` |
| `dns` | **Ad-blocking DNS**: *Yes* · *No blocking, dns.google* · *None*. `now` is a server: someone chose it, so the first option is to keep it. `recommended` is not in the profile: pass its name | `--dns yes`, `no` or a server |
| `privacy` | **Turn off** (several): *Microphone* · *Location* · *Personalised ads* · *Usage and error reports*. All are recommended; the microphone off also silences the remote's. `only_without_voice`: there is no switch, it goes with the assistant in Aggressive | `--privacy` and `microphone`, `location`, `ads`, `usage`; alone, none |

## Call 2: how they use it

| `ask` | Question and options | Saved with |
|---|---|---|
| `dock` | **Apps on the home screen** (several; two questions if there are more than 4): the ones in `apps`. Those in `go_if_left_out` are disabled if nobody picks them: say so | `--dock`, live TV first, then in the order picked; the rest in `--hide`, which stay in the library |
| `apps` | **Apps to install** (several): those of `apps/catalog.json` still at false, with their description, and *None* | `--apps <id> …`; alone, none |
| city | Only with the clean home: **Weather city**, where the TV will live, which may not be this house | [after.md](after.md) |
| `hdmi` | Only if it lists something: **What is on each HDMI** and the name to show. Never copy names from another TV | [after.md](after.md#hdmi-names) |

## Call 3: only if it applies

| When | Question and options | Saved with |
|---|---|---|
| Aggressive, one per entry of `keep` | **Voice assistant** · **AirPlay and screen mirroring** (Chromecast always stays) · **The maker's updater** (updates bring back what was disabled; if it includes the firmware, the model's README says so: tell them) · **Pairing Bluetooth remotes** · **Screen reader**: *Keep* · *Remove* | `--keep voice cast …`, every value at once; alone, none |
| They mentioned smart home | *Smart Life / Tuya* → `docs/guides/home-automation.md` · *Home Assistant* → `docs/guides/home-assistant.md`. Which devices get a button, and whether they are on this Wi-Fi: if the TV will live in another house, they can only be tried there | |
| They mentioned channels or HDMI-CEC | Tune and sort them → `docs/guides/channels.md` · The TV follows the device on HDMI → `uv run run.py adb shell settings put global hdmi_control_enabled 1`, and the same with `hdmi_control_auto_wakeup_enabled` and `hdmi_control_auto_device_off_enabled` | |
