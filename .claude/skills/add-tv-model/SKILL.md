---
name: add-tv-model
description: Creates and publishes the Tuned TV profile of a TV model that does not have one yet - builds its package and settings lists from the TV itself and the closest profile, tests it, writes its README and opens the pull request. Use when run.py detect returns no profile, or when someone asks to add, create or publish a profile for a TV model.
---

# A profile for a new model

A profile describes a **model**, for anyone who has it. Nothing of the household goes in: no names, city, Wi-Fi,
accounts, IP addresses (write `<tv-ip>`) or serials, and no choices of this house (those are `run.py choose`).

## 1. Create it

`uv run run.py detect --json` gives brand, model, chip and `similar`, the closest profiles.

1. Copy `profiles/_template` to `profiles/<brand>-<model>-<chip>`, lowercase.
2. `profile.env`: `PROFILE_NAME`, `ABI`, and `MATCH_PROP` with its `MATCH_VALUE`: the most specific property
   (`ro.product.model` if it names the model; else `ro.product.name`, a brand property or the fingerprint).
3. `uv run run.py detect --json` must now return it as `profile`.
4. `uv run run.py engine --action audit` saves the package list, read only, in
   `~/.tv-opt/devices/<profile>-<id>/backups/<run>/before/packages.installed`.

## 2. Fill the lists

Cross that package list **with a script**, not by reading it, with:

- the `similar` profiles, and those of the same system (`xiaomi-mitv-mosr4-mt5867` and `tcl-c845-mt9615` for Google TV,
  `fire-tv-4k-2-aftkm` for Fire OS);
- cleanyourtv's tested lists: `examples/<model>/debloat.txt` and `docs/devices/` in
  https://github.com/Gathin23/cleanyourtv;
- for Fire OS, dumbtv's catalogue (https://github.com/humblemuzzu/dumbtv, CC BY-SA 4.0: cite it in the README).

Read only what matches nothing, and look those packages up. When in doubt, leave a package alone.

One package per line: `package [disable|uninstall] [cost]   # reason`.

- `packages.remove`: ads, telemetry, demos and what nobody misses.
- `packages.caution`: what someone may miss, with its cost: `apps` (a factory app), `home` (only serves the stock
  home), `voice`, `cast`, `updates`, `remote` (pairing Bluetooth remotes), `access` (screen reader).
- `# KEEP package   # why` for what looks removable and is not.
- Never: `lib/protected.list`, picture, sound, inputs, tuner, DRM or firmware updates.
- `uninstall` only for a persistent package that restarts while disabled.

`settings.conf`, `appops.conf`, `props.conf`, `remap.conf` and `launcher/config.json`: start from the closest profile
and keep only what this TV has. The clean home's key services go in `remap.conf`
(`secure enabled_accessibility_services com.gathin.tvhome/.HomeKeyService` and `secure accessibility_enabled 1`), and
`"restore_key_services": true` in `config.json`. The stock home stays as a commented line: `run.py stock-home off`
disables it.

A first `README.md` with the model table, and `uv run pytest tests/test_profiles_catalog.py -q`.

## 3. Test it

Follow the skill `optimize-tv` from its step 4, the form included: a new model does not skip it. A package reported as
not on this TV is a typo in the profile: fix it.

## 4. Write it up

`README.md` and `README.es.md` like `profiles/xiaomi-mitv-mosr4-mt5867/`: model table, what it does and what it costs,
results, remote buttons, good to know, how to use and undo it. Add the model's row to "Tested models" in both root
READMEs, with the figures of `results.md`. Pin its plan:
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
