# Fire TV Stick 4K (2nd gen, 2023) · AFTKM

[Español](README.es.md)

| | |
|---|---|
| Model | AFTKM "karat" (`ro.product.model`) |
| System | Fire OS 8.1.8.6 (RS8186/3977), based on Android 11 (SDK 30) |
| Chip | MediaTek MT8696, 4 cores, 32-bit (`armeabi-v7a`) |
| Memory | 1.7 GB |
| Connection | ADB over Wi-Fi, port 5555 ([Fire TV guide](../../docs/guides/fire-tv.md)) |
| Tested | December 2026, on one stick |

## What this profile does

- **Disables 66 packages**, 38 in `packages.remove` (ads, ACR, telemetry, demos) and 28 in `packages.caution` (Alexa,
  Amazon's own apps, its screensaver, the forced updater). Nothing is uninstalled.
- **Background work off** for eight packages Amazon protects (`appops.conf`), the OTA updater among them.
- **Settings:** ad tracking limited, no usage upload, no heads-up notifications, ad-blocking private DNS, faster window
  animations. The screen sleeps after 20 minutes.
- **Clean home** over Amazon's, which cannot be disabled: opening Amazon's home or pressing Home from an app
  showed the clean one half a second later.

**What it costs:** the microphone button does nothing, and Fire OS no longer forces updates, security fixes included.

**After a restart** the clean home comes up by itself. Android 11 refuses to open a screen for an app with nothing
visible, and this stick boots slowly, so the launcher waits for its cover to be drawn and keeps looking until it is in
front. Amazon's home still runs underneath: without root it can be covered, not removed. Android sometimes refuses the change
from Amazon's home to the clean one, so the launcher sends it again while Amazon's stays in front.

## System updates

Another AFTKM that updated with packages disabled could not open Settings or most apps until they were restored
(cleanyourtv #2950). So `update_warning` in `launcher/config.json` puts a warning over the updater's screens, with "Don't
update" selected, and Home says so once if an update got in.

It warns, it does not block. An update that installs with no screen is only noticed afterwards, and *Settings → My Fire
TV → About → Check for updates* is part of Settings, not of the updater, so it is not covered. The warning was tested
with another app standing in for the updater: Fire OS does not let ADB open the real screens.

## Left alone on purpose

- `com.amazon.vizzini`, Alexa's voice service, stays running (about 35 MB): it is in `lib/protected.list`, because
  disabling it can leave a window on screen that cannot be closed.
- `com.amazon.ftvspatial`: without it, the side menu of Amazon's home stopped working on 8.1.8.6.
- `com.amazon.imp`: suspected of a black Amazon home on an AFTKRT.
- `animator_duration_scale`: at 0.5 the side menu closes without opening anything.
- The system screensaver is off: Fire OS force-stops the app that provides it. The clean home shows its own clock after
  3 minutes.

## Known limits

- **The Appstore shows Amazon's menu and ads.** On 8.1.8.6 the store is a tab of Amazon's home. Its tile opens that tab,
  and Home, or Back until nothing is left to close, returns to the clean home.
- **Idle CPU did not go down** (5.4 % before, 6.2 % after); Amazon's audio service uses the most, before and after.

## Use

```bash
export TV_SERIAL=<tv-ip>:5555
uv run run.py launcher --profile fire-tv-4k-2-aftkm
uv run run.py engine --profile fire-tv-4k-2-aftkm --action all --include-caution --dry-run
uv run run.py engine --profile fire-tv-4k-2-aftkm --action all --include-caution
uv run run.py check --profile fire-tv-4k-2-aftkm --include-caution
uv run run.py engine --profile fire-tv-4k-2-aftkm --action rollback --all   # back to how it came
```

The results are in [`results.md`](results.md).

## Credits

Package lists, privacy settings and warnings adapted from [dumbtv](https://github.com/humblemuzzu/dumbtv) (MIT; device
catalogue CC BY-SA 4.0) and [cleanyourtv](https://github.com/Gathin23/cleanyourtv).
