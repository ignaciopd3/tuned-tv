---
name: optimize-tv
description: Sets up a TV or streaming stick from start to finish with Tuned TV through clickable questions - prepares the computer, finds and detects the TV, cleans it at the chosen level, installs the clean home and apps, and checks everything after a cold reboot. Use when someone says "vamos con esta TV", "ahora vamos con esta tele", "empezamos", "tele nueva", "nueva TV", "new TV", "set up this TV", "optimize this TV" or "haz todo para esta tele", "deja la tele de fábrica", "undo this TV", or asks to debloat, speed up, change, undo or set up a TV with this repo.
---

# Set up a TV

Follow the steps in order. Talk to the person in their language. Run everything from the repo folder.

## Rules

- **Every question is an `AskUserQuestion` form**, never a list to read and answer in text. At most 4 questions per
  form and 4 options per question; put the recommended option first; "Other" is always there for free text. Group the
  questions: one form in Quick mode (two with Aggressive), up to three in Guided. Never ask what `scan` or `detect`
  already answered.
- What only the person can do goes in short numbered steps, then wait.
- Use the scripts, with `--json` where they have it. Do not read package lists, plans or `backups/` unless a step
  fails. `uv run run.py adb …`, not `adb`.
- Nothing changes on the TV before the person clicks Apply (step 5). One go covers the whole package.
- The household's choices go in `run.py choose`, never in `profiles/`: a profile describes a model and is public.
- Never call a TV done with an unexplained ✗, or before the check after the cold reboot.
- Something asked for halfway goes into its own step: say when, and do not leave the one you are on.
- More than one TV: `detect` again every time you change TV.
- If something fails, read [troubleshooting.md](troubleshooting.md). Only then.

## 1. This computer

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1     # Windows
```
```bash
sh setup.sh                                            # macOS, Linux
```

If `uv` is not found afterwards, open a new shell.

## 2. Find the TV

`uv run run.py scan --json` gives `ip`, `platform`, `brand`, `model`, `ready` (debugging already open), `guide` and
`engine` (whether this tool can change that system).

- **One TV, ready:** go on to step 3.
- **Several:** a form with them, one option each.
- **None, and debugging is on or this is a [phone](../../../docs/guides/phone.md):** ask for the IP in the TV's network
  settings; step 3.
- **None:** a form with the brand: Android TV or Google TV (TCL, Xiaomi, Sony, Philips…), Fire TV, LG, Samsung.
- **Not ready:** read only its `guide` (`.es.md` in Spanish), give its steps in five lines or fewer, and scan again when
  the person says it is done.
- **`engine` false (LG, Samsung):** go on with [lg-samsung.md](lg-samsung.md) instead of steps 3 to 7.

## 3. Detect it

`uv run run.py detect --serial <ip> --json`. The person accepts "Allow debugging?" on the TV, with "Always allow".
From here the other commands know the TV and its profile.

- `profile` set: read the "Good to know" part of `profiles/<profile>/README.md`, nothing else.
- `profile` null: a new model, the usual case. `uv run run.py draft --json` writes its profile from earlier cases, the
  same board first. Say in one line what it started from (`based_on`) and go on: look nothing up, ask nothing.
- `seen_before` true (also from `draft`): this TV was already set up, here or on another computer, and has just handed
  over its backups and choices. Ask with a form: **Change something** (step 4; what is not named stays) ·
  **Check and repair** (step 6.7) · **Leave it as it came** ([undo.md](undo.md)).

## 4. The form

**Always send it, before any `choose`**, also when they said "do everything" or the model is new. What they already
said decides which option goes first; it does not answer the form. "As clean as possible" is not a yes to losing the
voice or AirPlay.

One `AskUserQuestion` call:

1. **Mode** — *Quick*: the recommended choice for the rest · *Guided*: decide each thing.
2. **Clean-up** — *Moderate (recommended)*: ads, tracking and factory apps that are not on the home screen ·
   *Safe*: only ads, tracking and what nobody misses · *Aggressive*: also voice assistant, AirPlay, screen mirroring
   and the maker's updaters. If they pick it, ask form 2 of [guided.md](guided.md) too, also in Quick mode.
3. **Extras** (several) — *Clean home screen* · *Ad-blocking DNS* · *Catalog apps* · *Smart home*. Say in the question
   that the first two are recommended.
4. **Privacy** (several) — *Microphone off* · *Location off* · *Personalised ads off* · *Usage and error reports off*.
   Say in the question that all four are recommended, and that the microphone off also silences the remote's.

Guided: go on with [guided.md](guided.md). Catalog apps or smart home: its forms 3 and 4, also in Quick mode. Clean home
screen: ask the weather city too, in the next form. It is where the TV will live, which may not be this house.

Save it all with one command (what is not named keeps its value):

```
uv run run.py choose --level moderate --clean-home yes --dns yes --dock <pkg> <pkg> … --hide <pkg> …
```

- `--dock`: only the apps they use, from `apps` in `detect`: live TV first, then streaming. An app on the dock is never
  disabled. Every other app goes to `--hide`: it stays in the library. Leave no gaps.
- DNS not wanted: `--dns no`. Clean home not wanted: `--clean-home no`, and skip step 6.2 and 6.4.

## 5. The plan and the go

`uv run run.py engine --action all --dry-run --json` gives the number of changes and `costs`, what stops working:
`voice`, `cast`, `updates`, `apps`, `remote` (pairing Bluetooth remotes), `access` (screen reader), `home` (parts of
the stock home).

`rejoin_wifi`: first, the person forgets the Wi-Fi in the TV's settings and joins it again; then `detect` and this step.

Say in three lines: what will be done, what will stop working, which apps go on the dock. Then a form: **Apply** ·
**See the detail** (show the `plan` file and ask again) · **Change something** (back to step 4) · **Cancel**.

## 6. Do it

The TV idle at its home screen.

1. `uv run run.py measure`
2. `uv run run.py launcher` — the clean home goes first: the engine's settings point at it. It waits until the stock
   home is in front.
3. `uv run run.py engine --action all --json`
4. `uv run run.py stock-home off` — Home goes to the clean one; if it does not, it undoes itself and says why.
5. `uv run run.py apps`, if any were chosen.
6. The privacy switches they picked and the weather city: [guided.md](guided.md#privacy-switches-and-weather-city).
7. `uv run run.py check --json` — fix each entry of `missing` by running its step again.

If the model's README gives another order, it wins.

## 7. Finish

Read [finish.md](finish.md): try things out, cold reboot, measure, close ADB and say what is left.
