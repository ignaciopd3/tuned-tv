# Google TV Streamer (kirkwood) · MediaTek MT8696

[Español](README.es.md)

| | |
|---|---|
| Identifier (`MATCH_PROP`) | `ro.product.name = kirkwood` |
| Model | `Google TV Streamer` (2024) |
| Chip | MT8696 |
| System | Google TV, Android 14 (SDK 34), build `UTTK.260317.003` |
| ABI | `armeabi-v7a` |
| Connection | ADB over Wi-Fi, port 5555, with USB debugging on ([Android TV guide](../../docs/guides/android-tv.md)) |
| Tested | 31 December 2026, on one device |

## What this profile does

- **Removes** telemetry, ad services, the partner app installer, Play Games, Play Movies, Health Connect, the calendar,
  TalkBack and the Ambient screensaver (`packages.remove`).
- **With `aggressive`**, also Google's Assistant and voice: no voice search or dictation (`packages.caution`).
- **Keeps** Chromecast, the phone remote, system updates and the remote's firmware updater.
- **Settings:** animations at 0.25, no background Wi-Fi scanning, no error reports, the launcher's clock as the
  screensaver and a private DNS with the HaGeZi Ultimate list, which blocks ads and trackers.
- **Permissions (`appops.conf`):** the video apps that worked by themselves do nothing until someone opens them. Spotify
  is left out.

## Results

In [`results.md`](results.md): CPU from 18.6% to 5.8% and 130 MB more available memory, with one measurement before and
one after. The DNS and the app limits came later and have not been measured.

**Not tried:** the remote's own buttons (Home, YouTube, Netflix, a held volume), casting from a phone, and the apps with
the HaGeZi Ultimate DNS: only that their servers answer.

## Google's home is covered, not removed

**Do not use `run.py stock-home off` on this model.** According to cleanyourtv, without `launcherx` the Home button goes
to `setupwraith`, which can restart the system in a loop; and without `setupwraith` Chromecast fails, because it holds
its credentials. So the profile uses `stock_home_redirect`, as on Fire OS: the launcher's accessibility service swaps
Google's home for the clean one.

On Android 14 the launcher needs patch `0050`, which opens the home straight from that service. Without it, it uses an
alarm that depends on `device_config alarm_manager min_futurity`: set to 0 it worked, but it was cleared on its own
within the hour and Google's home stayed in front again, ads included.

## Good to know

- `key_filter` is `false`: according to cleanyourtv, with key filtering a held volume button stops after a few steps.
- The "ADB open" warning shows while debugging is on.

## Undo

```bash
uv run run.py engine --action rollback --all
uv run run.py launcher --remove
```

## Credits

Notes and starting list: [cleanyourtv](https://github.com/Gathin23/cleanyourtv) (MIT),
`examples/google-tv-streamer-4k-kirkwood`.
