# After the engine: privacy, weather city, HDMI names and buttons

## Privacy switches and weather city

The engine does not undo these, so say how each one goes back. `<user>` is 0, and every other one in
`uv run run.py adb shell pm list users`.

| Switch | Off | Back |
|---|---|---|
| Microphone, Android 12 or later | `uv run run.py adb shell cmd sensor_privacy enable <user> microphone` | the same with `disable` |
| Microphone, older | nothing to run: it goes with the voice assistant in Aggressive. With another level, say that it stays on | |
| Location | `uv run run.py adb shell settings put secure location_mode 0` | the value that `settings get` gave before |
| Personalised ads | `uv run run.py adb shell am start -a com.google.android.gms.settings.ADS_PRIVACY`, and *Delete advertising ID* there | the same screen |
| Usage and error reports | the TV's settings → Device preferences → Usage and diagnostics, and the maker's own equivalent | the same screen |

Read each one back before calling it done.

**Weather city:** open the weather app, *Change city*, `uv run run.py adb shell input text <city>` and Enter. Pick the
one in the right country, and check it on the home screen.

## HDMI names

`uv run run.py adb shell dumpsys tv_input` lists the inputs with their ids, and `dumpsys hdmi_control` which device is on
each port. The names go in one setting, `<id>,<name>` joined with `:`, each part URL-encoded:
`settings put secure tv_input_custom_labels <value>`. Read the old value first: it is the way back. Seen working on a TCL
C845; on another TV, check it on the screen.

## Remote buttons

The profile already maps the model's buttons. To change one, find its code with the real remote (the person presses it
while `uv run run.py adb shell timeout 15 getevent -l` runs; `input keyevent` skips the accessibility services and
proves nothing) and write the whole `app_keys` list, with the profile's other entries, under `launcher` in
`~/.tv-opt/devices/<profile>-<device>/answers.json`.
