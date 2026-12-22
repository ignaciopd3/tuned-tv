# Finish

## 1. Try it out

A form, several options: *Everything works* · *Something in picture, sound or HDMI fails* · *The remote or an app
fails* · *Wi-Fi or casting fails*. Before it, ask them to try Wi-Fi, each HDMI input, live TV, sound, the remote's
buttons, their apps and casting.

Something broke: `uv run run.py choose --keep <package or cost> …`, undo with `uv run run.py engine --action rollback`
(if the first-boot wizard was disabled, `uv run run.py stock-home on` first) and run the engine again.

## 2. Cold reboot

Everything has to come back on its own. For the person:

1. Unplug the TV from the wall.
2. Wait 30 seconds, plug it in and turn it on with the remote.
3. Leave it on the home screen and say so.

Then `uv run run.py detect --json` until it answers, and `uv run run.py check --json`. Something that comes back after
a reboot has a cause: find it, do not just apply it again.

## 3. Measure

After a few idle minutes at the home screen: `uv run run.py measure` and `uv run run.py results`. Give the figures,
memory and CPU before and after, in one line.

`results` writes `profiles/<profile>/results.md`. It is part of the profile: for a TV that already had one, take the
change out with `git checkout -- profiles/<profile>/results.md` unless it is going to be published.

## 4. Close ADB

`uv run run.py adb shell "settings put global adb_wifi_enabled 0; settings put global adb_enabled 0"`. Then
`uv run run.py adb disconnect`, and `uv run run.py adb connect <ip>:5555` must fail. If it still connects, the person
turns debugging off in Developer options.

## 5. Say what is left

- What was done, what no longer works and the figures.
- **From now on, any computer will do:** the TV carries its backups and choices, readable only over ADB. Whoever has
  Claude Code clones this repo and says "empezamos" to change it, or "deja la tele de fábrica". `~/.tv-opt/devices/`
  keeps a second copy; it holds the TV's identifiers, so it is not to be shared.
- To undo everything: [undo.md](undo.md).
- What only they can do: the weather city, signing in to apps, and logging out of Claude on this computer.
- New model, or a real fix to a profile: offer to publish it (skill `add-tv-model`, step 5).
