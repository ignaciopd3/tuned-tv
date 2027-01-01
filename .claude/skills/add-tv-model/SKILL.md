---
name: add-tv-model
description: Creates and publishes the Tuned TV profile of a TV model that does not have one yet - drafts it from earlier cases with one command, refines its lists, tests it, writes its README and opens the pull request. Use when someone asks to add, create, improve or publish a profile for a TV model. To set up a TV whose model is new, use optimize-tv, which drafts the profile by itself.
---

# A profile for a new model

A profile describes a **model**, for anyone who has it. Nothing of the household goes in: no names, city, Wi-Fi,
accounts, IP addresses (write `<tv-ip>`) or serials, and no choices of this house (those are `run.py choose`).

## 1. Draft it

`uv run run.py detect --serial <tv-ip> --json`, and with `profile` null, `uv run run.py draft --json`. It changes
nothing on the TV. It writes `profiles/<brand>-<model>-<chip>/` whole, from whoever was there before: a profile of the
same board, one of the brand, the others, and the community's TVs (`lib/community.json`). `based_on` says which.

Afterwards `detect` must return it as `profile`. Check `MATCH_VALUE` in `profile.env`: it has to name this model, not a
whole range.

## 2. Refine the lists

Only to publish it or if the person asks: the draft is already safe to use. Read the end of `packages.caution`, what had
too little evidence, and look up each one:

- in the `based_on` lists: `examples/<model>/` in https://github.com/Gathin23/cleanyourtv, whose comments and README say
  what broke; for Fire OS, https://github.com/humblemuzzu/dumbtv (CC BY-SA 4.0: cite it in the README);
- on the TV: `uv run run.py adb shell dumpsys package <package>` shows what it listens to.

One package per line: `package [disable|uninstall] [cost]   # reason`.

- `packages.remove`: ads, telemetry, demos and what nobody misses.
- `packages.caution`: what someone may miss, with its cost: `apps` (a factory app), `home` (only serves the stock
  home), `voice`, `cast`, `updates`, `remote` (pairing Bluetooth remotes), `access` (screen reader).
- `# KEEP package   # why` for what looks removable and is not. It also protects the drafts of other TVs: write one for
  everything that broke.
- Never: `lib/protected.list`, picture, sound, inputs, tuner, DRM or firmware updates.
- `uninstall` only for a persistent package that restarts while disabled.

Then `uv run pytest tests/test_profiles_catalog.py -q`.

## 3. Test it

Follow the skill `optimize-tv` from its step 4. A package reported as not on this TV is a typo in the profile: fix it.

## 4. Write it up

`README.md` and `README.es.md` like `profiles/xiaomi-mitv-mosr4-mt5867/`, instead of the draft's: model table, what it
does and what it costs, results, remote buttons, good to know, how to use and undo it. Add the model's row to "Tested
models" in both root READMEs, with the figures of `results.md`. Pin its plan:
`TVOPT_UPDATE_GOLDEN=1 uv run pytest tests/test_golden_plans.py` (PowerShell: `$env:TVOPT_UPDATE_GOLDEN=1` first).

## 5. Publish it

A form first: *Open the pull request* · *Leave it on this computer*. If they want it published:

1. Read the diff looking for anything of the household. Then `git switch -c tele/<profile>`, `git add` the profile,
   the golden plan and the READMEs, and run `uv run pytest` and `uv run python -m tvopt.core.privacy` (it reads what
   git tracks, so after `git add`).
2. `gh auth status`. Without a session, the person runs `gh auth login --hostname github.com --git-protocol https
   --web` and signs in. Remember whether there was one before.
3. Commit with that account's noreply address, set in this repo only: `git config user.email
   "<id>+<login>@users.noreply.github.com"` (`gh api user` gives both).
4. `git push -u origin tele/<profile>` and `gh pr create`. Without write access, `gh repo fork --remote` first. Never
   push to `main` and never merge.
5. On someone else's computer, take the session out if it was not there before: `gh auth logout --hostname
   github.com`, `git config --unset user.email`, and check with `gh auth status`.
