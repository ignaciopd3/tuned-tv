# How Tuned TV works

[Español](how-it-works.es.md) · [Back to the README](../README.md)

```
profiles/<tv>/  ──►  engine (run.py engine)  ──►  the TV, over ADB
                       snapshot → audit → plan → apply in one batch → verify
                       └─► ~/.tv-opt/devices/<profile>-<id>/backups/<run>/  (snapshots, plan, rollback.sh; never committed)
launcher/       ──►  run.py launcher: cleanyourtv + patches → build (cached) → install → theme
run.py measure    ──►  ~/.tv-opt/devices/<profile>-<id>/backups/medidas/<time>.json and .md, compared with the previous one
```

## Profiles

One folder per TV model, under `profiles/`. Every list line carries its reason after `#`, and a missing file simply
means "nothing of that kind".

| File | What it holds | Format |
|---|---|---|
| `profile.env` | Name and the property that identifies the model; the engine refuses any TV that does not match | `PROFILE_NAME=…`, `MATCH_PROP=ro.…`, `MATCH_VALUE=…` |
| `packages.remove` | Packages to disable | `package [disable\|uninstall] [cost]   # reason` |
| `packages.caution` | Optional packages, only with `--include-caution`; `# KEEP package` documents what stays on purpose | same |
| `settings.conf` | Android settings | `system\|secure\|global  key  value   # reason` |
| `appops.conf` | App permissions, such as background work | `package OPERATION mode   # reason` (`allow`, `ignore`, `deny`, `default`, `foreground`) |
| `props.conf` | Log levels (`log.tag.*` and `persist.log.tag.*` only; nothing else is possible without root) | `property level   # reason` |
| `remap.conf` | Remote buttons, where the firmware reads them from settings | same as `settings.conf` |
| `launcher/config.json` | The clean home's theme and behaviour | cleanyourtv's theme keys plus Tuned TV's |
| `README.md` | What the profile does on that model, why, its quirks and measurements | Markdown (and `README.es.md`) |

`lib/protected.list` lists packages that no profile can touch: launchers, keyboards, Wi-Fi, HDMI, DRM, the TV app and
Prime Video on Fire OS. The engine also protects whichever keyboard is active on each TV.

### A model without a profile

`uv run run.py draft` writes its profile, without changing anything on the TV. It reads the model and its packages, and
looks for whoever was there before. For each package, the first one that names it decides:

1. a profile here of the same board (`G08`, `MiTV-MOSR4`…);
2. one of the same brand;
3. the other profiles, by majority;
4. the community: [`lib/community.json`](../lib/community.json) sums up the lists of about 490 TVs tested for
   cleanyourtv, the same board first, then the brand, then all of them.

A `# KEEP` in a profile of the board or the brand beats any list. The community needs a written reason and clearly more
TVs that removed the package than TVs that kept it. Whatever has too little evidence stays as it is, noted at the end
of `packages.caution`; Android's core, keyboards, inputs, DRM and live TV never enter a draft, and neither do the apps
the household installed. Settings, permissions and the clean home come from the closest profile, without the inputs of
another board. The remote's app buttons, which some TVs lose with the stock home, come from owners of the same board or
from three of the same brand that agree.

`tests/test_draft.py` hides each tested profile in turn and checks that the draft still finds at least 80 % of what it
removes.

### Costs and levels

A package that someone may miss carries its cost: `apps` (a factory app), `home` (only serves the stock home), `voice`,
`cast`, `updates`, `remote` (pairing Bluetooth remotes) or `access` (screen reader). `--level`, or what `run.py choose`
saved for that TV, decides what goes:

| Level | Disables |
|---|---|
| `safe` | `packages.remove`, except what has a cost |
| `moderate` | also what has no cost in `packages.caution`, and the factory `apps` that are not on the dock |
| `aggressive` | everything, like `--include-caution` |

What is marked `home` goes at any level if the clean home was chosen, and stays if it was refused. Without a level,
`packages.remove` goes whole and `packages.caution` only with `--include-caution`, as always.

### What each household wants

Nothing is applied to a TV until someone has said what they want on it. The questions are asked by whoever prepares it,
on their computer or phone; the TV's screen shows nothing.

1. `run.py form` reads how the TV is now and says what has to be decided: how many packages each level would remove, what
   stops working among what this TV has, its DNS, its apps, which privacy switches are still on and what is plugged
   into the HDMI inputs. What is already done, or this TV does not have, is not asked.
2. `run.py choose` saves the answers in `~/.tv-opt/devices/<profile>-<id>/answers.json`. The first time it refuses if
   something was left out; after that, what is not named does not change.
3. The engine and the launcher refuse to touch a TV without answers. By hand, `--level` counts as one.

The profile is never edited for one house: what someone chose for theirs does not reach another TV.

## The engine

`uv run run.py engine --profile <tv> --action <action> [--dry-run] [--include-caution]`

1. **Connect and verify** that the TV is the profile's model (`MATCH_PROP` = `MATCH_VALUE`). If not, nothing happens
   (exit code 3).
2. **Snapshot:** packages (all, system, third-party, disabled), settings in the three namespaces, app permissions and
   log properties, read in one round trip.
3. **Audit and plan:** compare the profile with the snapshot. Only the differences go into the plan, so running a
   profile twice changes nothing the second time. Packages that do not exist on that TV are skipped with a warning.
   The first-boot wizard (`setupwraith`) stays while it owns the saved Wi-Fi: Android deletes the networks of an app
   when it is disabled, and the TV would drop off halfway. The engine says so, and it goes once the Wi-Fi has been
   forgotten and joined again in the TV's settings, or by cable.
4. **Apply** (without `--dry-run`): `rollback.sh` is written *before* anything changes, then the whole plan runs as
   one batch on the TV.
5. **Verify:** a second snapshot (`after/`) checks every change. Exit code 4 if something did not take.

Each run leaves a folder in `~/.tv-opt/devices/<profile>-<id>/backups/<date-time>/`: `before/`, `after/`, `plan.txt`, `apply.out`,
`rollback.sh` and `run.log`. Backups hold device data (the Android ID, for one), so git ignores them.

The TV carries the same folder in one file (`/data/local/tmp/tuned-tv.tgz`), written before each change and readable only
over ADB. When a computer connects, runs are added together and the newest choices win, so any computer can change or
undo what another did.

| Action | Does |
|---|---|
| `audit` | Read only: what the TV has and what the profile would change |
| `debloat` | `packages.remove` (and `packages.caution` with `--include-caution`) |
| `optimize` | `settings.conf`, `appops.conf` and `props.conf` |
| `remap` | `remap.conf` |
| `all` | All of the above |
| `rollback` | Undo the latest run, a given one (`--from <run>`) or all pending runs (`--all`), newest first. With `--dry-run` it only shows what would be undone |
| `factory` | With no backups to undo: brings back what the profile removes or changes, except `remap.conf` |

## Measuring

`uv run run.py measure --profile <tv>` changes nothing. It records, in a single batch:

- busy CPU over a sampling window, plus the busiest processes;
- available memory and swap;
- the processes using the most memory;
- the number of enabled packages;
- how many of 20 well-known tracking and ad servers the TV can still find (one ping each), which is what an ad-blocking
  DNS cuts.

The report is saved as JSON and Markdown and compared with the previous measurement. Measure with the TV idle at its
home screen: a playing video makes numbers incomparable.

## The launcher

`uv run run.py launcher --profile <tv> [--build-only] [--force]`

1. **Ready-made build:** `launcher/prebuilt.json` pins the release of a set of sources: their fingerprint, the signing
   certificate and the sha256 of each APK. It is used when those sources are the ones here and nothing of ours on the
   TV has another signature. Otherwise, steps 2 and 3.
2. **Source:** cleanyourtv at the commit in `launcher/patches/BASE`, plus `launcher/patches/*.patch` in order, plus
   the add-ons listed in `launcher/patches/ADDONS`. They are checked out in the cleanyourtv clone on a
   `tv-opt-<profile>` branch. What only one household wants, like a tile with its own picture, goes as patches in
   `~/.tv-opt/devices/<profile>-<id>/launcher/patches/`, applied last; with them the launcher is always compiled here.
3. **Build** with Gradle, with the launcher's unit tests. APKs are cached under `~/.tv-opt/cache`, keyed by a
   fingerprint of the patches, the add-ons and the signing key, so an unchanged launcher is never rebuilt.
4. **Install only what changed** (compared by hash with what the TV has), add-ons first and the launcher last. It
   waits until the TV's home screen is in front, because installing restarts the home screen and must not interrupt
   what is being watched.
5. **Theme:** `config.json`, the wallpapers and their captions are pushed through the launcher's content provider,
   only if they changed. What the engine removes from that TV is hidden too, so an app that the firmware enables again
   has no tile. The home screen then restarts and its key helpers are bound again.
6. **Fire OS extras:** Fire OS keeps Home to its own launcher, so the profile sets `stock_home_redirect`, and the
   launcher's accessibility service sends Amazon's home back to it. With `restore_key_services`, `run.py launcher`
   also grants the permissions that bring accessibility back after a force stop (GuardRevival).

Each patch is one commit, with a message that explains what and why; reading
[`launcher/patches/`](../launcher/patches/) in order tells the launcher's story.

## Tests

- **Unit tests** cover parsing, plans, measurements, the launcher pieces and the privacy scan, and need no TV.
- **Engine scenarios** (`tests/test_engine_scenarios.py`) run full actions against a simulated TV
  (`tests/fake_adb.sh`, `tests/fake_device.sh`): apply, rollback, protected packages and connection errors.
- **CI** runs ruff, ruff format, pyright, pytest and `python -m tvopt.core.privacy` on every push and pull request.
