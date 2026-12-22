---
name: add-feature
description: Extends the Tuned TV code in the right place - a new command, a new kind of change the engine can apply and undo, a new TV system, a catalog app or a launcher patch - with its tests, translations and docs. Use when someone asks to add, change or fix a feature of this repo, rather than to set up a TV or to add a TV model.
---

# Add a feature

Find the case and touch only its files. If something does not fit any, propose where it goes before writing it.

| What | Where | Model to copy |
|---|---|---|
| A command | `tvopt/commands/<name>.py` with `add(sub)` and `run(args)`, and its name in `COMMANDS` (`tvopt/cli.py`) | `commands/scan.py` |
| Something new to change on the TV, that can be undone | `tvopt/features/changes/<name>.py` (contract: `ChangeKind` in `tvopt/core/contracts.py`) and `KINDS`; its reader in `core/manifests.py`; its reading in `platforms/android/snapshot.py` | `features/changes/appops.py` |
| Another kind of feature | `tvopt/features/<name>.py` | `features/stock_home.py` |
| A TV system | `tvopt/platforms/<id>/`, its line in `tvopt/platforms/__init__.py`, `setup/scan.py` to recognise it, and its guide in both languages | `platforms/android/` |
| A dependency of this computer | `ENSURE` in `tvopt/setup/deps.py`: downloaded to `~/.tv-opt/tools`, with its published checksum | `ensure_adb` |
| An app to install | `apps/catalog.json`, with its package and signing certificate | the entries there |
| The launcher or its add-ons | a patch in `launcher/patches/` (CONTRIBUTING.md) | the last one |
| Something of one household | not code: an answer (`tvopt/core/answers.py`) or the private layer | |

## Rules

- `core` imports nothing else from `tvopt`; `tests/test_architecture.py` checks the layers.
- Heavy imports go inside `run`, so `run.py --help` stays fast.
- Messages in Spanish inside `tr()`, with their English in `tvopt/core/i18n_en.py`. Comments in Spanish.
- What changes a TV goes through the engine, with its plan, snapshot and undo. If it cannot, it has its own way back,
  like `stock-home on`.
- A command the skills use has `--json`, in one short line.

## Order

1. A test that fails: a scenario on the simulated TV (`tests/test_engine_scenarios.py`) if it changes a TV.
2. The code, the smallest that passes it.
3. The docs in both languages: `docs/how-it-works.md`, and the map in `CLAUDE.md` if a folder is new.
4. The checks in `CLAUDE.md`, all green. A refactor leaves `tests/golden/` untouched.
