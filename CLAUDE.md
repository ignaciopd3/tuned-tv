# Tuned TV

Remove ads, bloat and tracking from smart TVs and streaming sticks over the network, measure the result, and undo it
whenever you want. Android TV and Google TV and Fire OS are supported and tested; LG webOS and Samsung Tizen have
guides and are on the way. Start with [README.md](README.md) and [docs/how-it-works.md](docs/how-it-works.md).

**A new TV ("empezamos", "set up this TV", "haz todo para esta tele"): follow `.claude/skills/optimize-tv/SKILL.md` in
full**, also for a model without a profile: `run.py draft` writes it. To publish a profile: `add-tv-model`. A change to
this code: `add-feature`.

## Map

```
run.py                 single entry point: setup, scan, detect, draft, form, choose, engine (motor), launcher,
                       stock-home, apps, check (comprobar), measure (medir), results (resultados), adb
apps/catalog.json      third-party apps `run.py apps` can install, each with its package and signing key pinned
tvopt/cli.py           the list of commands; each one is a module in tvopt/commands/
tvopt/core/            shared, knows nothing about any TV: contracts, profiles, manifests, answers, i18n, privacy scan
tvopt/platforms/       TV systems and what each allows (__init__.py); android/ has the ADB client, the engine (snapshot,
                       plan, apply, rollback, verify), detect, draft (a profile for a new model), check, measurement
tvopt/features/        what can be done to a TV: changes/ (one module per kind of change), launcher/, apps, stock_home
tvopt/setup/           what this computer needs, and finding TVs on the network
profiles/<tv>/         one folder per TV model: profile.env, packages.remove, packages.caution, settings.conf,
                       appops.conf, props.conf, remap.conf, launcher/config.json, README.md
private/               optional and git-ignored: a maintainer's own repository, cloned here. private/profiles/<tv>/<file>
                       replaces that file of the public profile; private/privacidad.txt adds rules to the privacy scan
profiles/_template/    start here for a new model
~/.tv-opt/             outside the repo: tools, caches and devices/<profile>-<id>/ with each TV's backups, measurements
                       and answers
lib/protected.list     packages no profile may touch (the engine refuses them)
lib/community.json     what cleanyourtv's tested lists know, summarised for `draft` (platforms/android/community.py)
launcher/              patches on top of cleanyourtv (version in launcher/patches/BASE), shared add-ons and wallpapers
tests/                 pytest: unit tests and full scenarios against a simulated TV (tests/fake_*.sh)
docs/guides/           how to enable developer mode or debugging on each system
```

The code comments are in Spanish; documentation is in English and Spanish (`*.es.md`). Contributions are welcome in
either language. Reply to people in their own language.

Everything a person sees is translated. Python messages are written in Spanish inside `tr()` (`tvopt/core/i18n.py`)
with their English text in `tvopt/core/i18n_en.py`; the language is the system's, or `TVOPT_LANG` (`en`, `es`). On the
TV, texts live in each app's `values/strings.xml` (English) and `values-es/` (Spanish). `tests/test_i18n.py` fails
if a message has no translation or bypasses `tr()`.

## Rules

- **Never change a TV without a plan first.** Every change goes through
  `uv run run.py engine --profile <tv> --action <...> --dry-run`, is shown, and is applied only when the person agrees.
  The engine takes a snapshot first and every run can be undone with `--action rollback`.
- **Always ask first, in Claude and not on the TV.** `run.py form` says what to ask about that TV, depending on its
  state; the engine and the launcher refuse until `run.py choose` has the answers. Never answer for the person.
- **Disable, never uninstall** system packages. The exception is a persistent package that restarts while disabled;
  then `uninstall` (`pm uninstall -k --user 0`, reversible with `install-existing`), with the reason in the line.
- **Respect `lib/protected.list`**: launchers, keyboards, Wi-Fi, HDMI, DRM, the TV app, updaters the person relies on.
  Adding to it is fine; removing needs a strong reason in the PR.
- **Measure before and after** (`uv run run.py measure --profile <tv>`) with the TV idle at Home; a playing video makes
  the numbers meaningless.
- **Install the launcher only with the TV's home screen in front** (`run.py launcher` waits for it), never over an
  HDMI input or an app.
- **No private data in the repo**: no IP addresses, e-mails, serials, account names, keys, tokens or `backups/`.
  `uv run python -m tvopt.core.privacy` must stay clean; CI runs it on every pull request.
- **Every line in a manifest says why** (`package   # reason`).

## Checks (all must pass before a commit)

```bash
uv run ruff check
uv run ruff format --check
uv run pyright
uv run pytest
uv run python -m tvopt.core.privacy
```

No change reaches a real TV before it passes the engine scenarios (`tests/test_engine_scenarios.py`).

## Adding a TV model

Follow [CONTRIBUTING.md](CONTRIBUTING.md): `run.py detect` and `run.py draft` write `profiles/<brand>-<model>-<chip>/`,
refine its lists, dry run, apply, measure, write `results.md` with `run.py results --profile <tv>`, and write the model's
README.md.
