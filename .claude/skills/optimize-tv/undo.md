# Leave the TV as it came

Works from any computer: the TV carries its own backups, unless it was set up before December 2026 or reset since.

## 1. Ask

A form:

- **Undo the changes (recommended)** — the factory apps, settings and home come back; their apps and sign-ins stay.
- **Factory reset** — the TV forgets everything: accounts, apps, channels, Wi-Fi. Only the person does it, in the TV's
  own settings (Device preferences → About or Reset). Nothing below is needed.

And, for the first one, whether the clean home is uninstalled too (its settings are lost) or stays unused.

## 2. Undo

The TV idle at its home screen.

1. `uv run run.py stock-home on` — the stock home first. Skip it if the clean home was never installed.
2. `uv run run.py engine --action rollback --all --dry-run` shows what will be undone; then the same without
   `--dry-run`.
3. Only if step 2 finds nothing to undo: `uv run run.py engine --action factory --dry-run`. It brings back whatever the
   profile removes or changes. Show the plan; when the person agrees, run it without `--dry-run`. Say its limits:
   - remote buttons that were remapped stay as they are;
   - an app the maker shipped disabled may come back enabled;
   - a DNS other than the profile's stays if the choices were lost: look at
     `uv run run.py adb shell settings get global private_dns_specifier`.
4. If they want it gone: `uv run run.py launcher --remove`. It refuses while the stock home is not back.
5. Catalog apps are theirs: ask before uninstalling any.
6. The privacy switches, if any was turned off: [guided.md](guided.md#privacy-switches-and-weather-city), last column.

## 3. Check

A cold reboot (unplug it for 30 seconds). Home opens the stock home, and Wi-Fi, HDMI, live TV and the remote work.
Then close ADB: [finish.md](finish.md), part 4.
