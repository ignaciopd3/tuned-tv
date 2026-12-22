---
name: tele-nueva
description: Sets up a TV from start to finish with Tuned TV on this computer - prepares the computer, connects and detects the TV, creates its profile if missing, asks every question in one message, measures, applies the full clean-up, the clean home and the apps, checks until nothing is missing (also after a cold reboot), publishes the profile and closes. Use when someone says "empezamos", "tele nueva", "nueva TV", "new TV", "set up this TV" or "haz todo para esta tele", or asks to set up, debloat or optimise a TV with this repo.
---

# New TV: do everything for this TV

You are on someone's computer, in a clone of Tuned TV, with no memory and no notes. This file is the whole procedure.
Follow steps 1 to 9 in order, without waiting to be reminded of anything. Talk to the person in their language (the
one they write in); this file is in English only for you.

## What "done" means

- **A TV is done only when** `uv run run.py check --profile <profile> --include-caution` shows no ✗, or every ✗ left
  has been explained to the person, **and the same holds after a cold reboot.** Never call a TV done with something
  unapplied that you did not mention.
- **The full package is the default.** Something stays out only if the person says so in the questionnaire (step 3):
  - debloat including `packages.caution` (`--include-caution`); only `# KEEP` lines stay, each with its reason;
  - settings: faster animations, the ad-blocking private DNS, the clean home's clock as screensaver;
  - app permissions (`appops.conf`) and quieter logs (`props.conf`) where the model needs them;
  - the clean home replacing the stock one, with its add-ons and its key services;
  - the remote buttons;
  - the catalog apps the person chose.

  Nothing of this is left optional or commented out "to be safe". That half job is what this procedure exists to
  prevent.

## How to work

- Ask in the text of your reply, never with pop-up question dialogs: they jump in while the person is typing.
- Choose the best option, not the first one that works, and say in one line why.
- What the person has to do (accept a prompt on the TV, press a button, unplug the TV, sign in) goes apart from the
  rest, highlighted, as numbered steps. Then wait for them.
- Never install over an app or an HDMI input someone is watching. `run.py launcher` and `run.py apps` wait for the
  home screen; if they time out, ask the person to press Home and leave the remote alone.
- Measure only at idle: home screen in front, nothing playing.
- TV menus: take the direct way (an `adb shell am start -a android.settings.…` intent or a `settings` command) or send
  several keys in one command (`adb shell input keyevent 20 20 23`). Never one key per round trip with a screen dump
  in between.
- No change without its plan: the engine's `--dry-run` is shown and the person says go, once, for the whole package.
- Never disable what carries the picture, the sound, the inputs, the tuner, DRM or firmware updates.
  `lib/protected.list` rules, and the engine refuses it anyway.
- Changes are supported on Android TV, Google TV and Fire OS. For LG webOS and Samsung Tizen there are only guides
  (`docs/guides/lg-webos.md`, `docs/guides/samsung-tizen.md`): follow them with the person; steps 4 to 7 do not apply.
- Never push to `main` and never merge a pull request.

## The shell (read before step 1)

Every command runs in a new shell: variables you set and the PATH changes of installers do not carry over. On
Windows, keep `JAVA_HOME`, `ANDROID_HOME` and `TV_SERIAL` as User environment variables and begin **every**
PowerShell command with this line, written out in full (`<refresh>;` in the commands below stands for it):

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User'); foreach ($n in 'JAVA_HOME','ANDROID_HOME','TV_SERIAL') { $v = [Environment]::GetEnvironmentVariable($n,'User'); if ($v) { Set-Item "env:$n" $v } }
```

On macOS and Linux, add the `export` lines to `~/.zshrc` or `~/.bashrc` and put them at the start of each command
too. Run everything from the repo folder.

## 1. Prepare this computer

See what is already there:

```powershell
<refresh>; git --version; uv --version; adb version; & "$env:JAVA_HOME\bin\java.exe" -version; Test-Path "$env:ANDROID_HOME\platforms\android-34"
```

Install only what is missing. Windows may ask for permission: the person clicks Yes.

```powershell
winget install -e --id Git.Git --accept-source-agreements --accept-package-agreements
winget install -e --id astral-sh.uv --accept-source-agreements --accept-package-agreements
winget install -e --id Google.PlatformTools --accept-source-agreements --accept-package-agreements
winget install -e --id Microsoft.OpenJDK.17 --accept-source-agreements --accept-package-agreements
```

`JAVA_HOME`, if it is not a JDK 17 already:

```powershell
$jdk = (Get-ChildItem 'C:\Program Files\Microsoft' -Directory -Filter 'jdk-17*' | Sort-Object Name | Select-Object -Last 1).FullName; [Environment]::SetEnvironmentVariable('JAVA_HOME', $jdk, 'User')
```

**Android SDK with platform 34.** Best: the command-line tools (no wizard, a fraction of Android Studio's size). Take
the current Windows link from https://developer.android.com/studio#command-line-tools-only ("Command line tools
only", `commandlinetools-win-…_latest.zip`) and run, as one command:

```powershell
<refresh>; $sdk = "$env:LOCALAPPDATA\Android\Sdk"; [Environment]::SetEnvironmentVariable('ANDROID_HOME', $sdk, 'User')
Invoke-WebRequest '<link>' -OutFile "$env:TEMP\cmdline-tools.zip"
Expand-Archive "$env:TEMP\cmdline-tools.zip" "$env:TEMP\cmdline-tools" -Force
New-Item -ItemType Directory -Force "$sdk\cmdline-tools" | Out-Null
Move-Item "$env:TEMP\cmdline-tools\cmdline-tools" "$sdk\cmdline-tools\latest"
1..20 | ForEach-Object { 'y' } | & "$sdk\cmdline-tools\latest\bin\sdkmanager.bat" --licenses
& "$sdk\cmdline-tools\latest\bin\sdkmanager.bat" "platforms;android-34" "build-tools;34.0.0"
```

Or `winget install -e --id Google.AndroidStudio`: the person opens Android Studio once and finishes its setup wizard
(Standard), which installs the SDK in `%LOCALAPPDATA%\Android\Sdk`; then More Actions → SDK Manager → Android 14
(API 34). Set `ANDROID_HOME` as above.

macOS and Linux:

```bash
brew install git uv openjdk@17 && brew install --cask android-platform-tools android-commandlinetools   # macOS
sudo apt install git adb openjdk-17-jdk && curl -LsSf https://astral.sh/uv/install.sh | sh             # Debian, Ubuntu
sdkmanager "platforms;android-34" "build-tools;34.0.0"     # on Linux, the command-line tools from the link above
# then export JAVA_HOME (the JDK 17 folder) and ANDROID_HOME (the SDK folder) in the shell profile
```

Then the project and cleanyourtv next to it, with its tools environment (uv brings the Python):

```powershell
<refresh>; uv sync; if (-not (Test-Path ..\cleanyourtv)) { git clone https://github.com/Gathin23/cleanyourtv ..\cleanyourtv }; uv venv ..\cleanyourtv\tools\venv --python 3.12; uv pip install --python ..\cleanyourtv\tools\venv\Scripts\python.exe -r ..\cleanyourtv\tools\requirements.txt
```

(macOS and Linux: `tools/venv/bin/python`.) `run.py launcher` moves that clone to the right commit by itself.

**The signing key.** If there is none, create it:

```powershell
<refresh>; if (-not (Test-Path "$HOME\.android\debug.keystore")) { New-Item -ItemType Directory -Force "$HOME\.android" | Out-Null; & "$env:JAVA_HOME\bin\keytool.exe" -genkeypair -keystore "$HOME\.android\debug.keystore" -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US" }
```

Tell the person now, and again at the end: this key signs the clean home, and Android only updates an app signed with
the same key. **Only this computer can update the clean home on this TV later**, or another one with a copy of
`~/.android/debug.keystore`; keep a copy somewhere safe. If the TV already has the clean home from another computer
(`adb shell pm list packages com.gathin.tvhome` lists it), installing fails with `INSTALL_FAILED_UPDATE_INCOMPATIBLE`:
bring that computer's key. Uninstalling the clean home wipes its settings, and only the person can decide that.

## 2. Connect and detect

1. Ask which TV it is: brand, and model if they know it. Give the person the steps of its guide, numbered and in their
   language: `docs/guides/android-tv.md` (Google TV, Android TV) or `docs/guides/fire-tv.md` (Fire TV); `*.es.md` in
   Spanish. They turn on developer options and debugging, and read you the TV's IP address.
2. Connect. The person accepts "Allow debugging?" on the TV, with "Always allow from this computer" ticked.
   `unauthorized` means the prompt is still waiting on the screen.

   ```powershell
   <refresh>; [Environment]::SetEnvironmentVariable('TV_SERIAL', '<tv-ip>:5555', 'User'); adb connect <tv-ip>:5555; adb devices
   ```

3. Detect the model, chip, system, apps and current home screen, and list what each profile matches on:

   ```powershell
   <refresh>; adb -s $env:TV_SERIAL shell "getprop ro.product.manufacturer; getprop ro.product.model; getprop ro.product.name; getprop ro.product.device; getprop ro.board.platform; getprop ro.build.version.release; getprop ro.build.fingerprint; getprop ro.product.cpu.abilist"
   adb -s $env:TV_SERIAL shell pm list packages -3
   adb -s $env:TV_SERIAL shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME
   Select-String -Path profiles\*\profile.env -Pattern '^MATCH_(PROP|VALUE)='
   ```

   A profile is this TV's when `adb shell getprop <its MATCH_PROP>` gives exactly its `MATCH_VALUE`.

4. **There is a profile:** read its whole `README.md` before going on. It has the model's order, quirks and limits.
   If the household wants something different from what the profile already chose (the dock, a `# KEEP` line), say so
   before touching anything and propose how to do it.
5. **There is none:** create it as `profiles/<brand>-<model>-<chip>`, lowercase (like `xiaomi-mitv-mosr4-mt5867`).
   - `Copy-Item -Recurse profiles\_template profiles\<profile>`, and in `profile.env`: `PROFILE_NAME`, `MATCH_PROP`
     (the most specific property: `ro.product.model` if it names the model, else `ro.product.name`, a brand property
     or the fingerprint), `MATCH_VALUE` and `ABI`.
   - Read-only snapshot with the package list: `uv run run.py engine --profile <profile> --action audit`, then
     `~/.tv-opt/devices/<profile>-<id>/backups/<run>/audit.md` and `before/packages.installed`.
   - Build `packages.remove` and `packages.caution` by crossing every package on the TV with:
     - cleanyourtv's tested lists, `..\cleanyourtv\examples\<model>\debloat.txt` (find the closest with
       `Select-String -Path ..\cleanyourtv\examples\*\tv.json -Pattern '<brand>|<model>|<chip>'`; device notes in
       `..\cleanyourtv\docs\devices\`);
     - for Fire OS, dumbtv's catalogue (https://github.com/humblemuzzu/dumbtv, CC BY-SA 4.0: cite it in the README);
     - the profiles here with the same brand, chip or system.

     One package per line, with its reason. Anything with a cost (voice, casting, updaters, the stock home, preinstalled
     apps someone might use) goes to `packages.caution`. Nothing from `lib/protected.list`.
   - `settings.conf`, `appops.conf`, `props.conf`, `remap.conf` and `launcher/config.json`: start from the closest
     profile (`xiaomi-mitv-mosr4-mt5867` and `tcl-c845-mt9615` for Google TV, `fire-tv-4k-max-aftka` for Fire OS)
     and keep only what this TV has and accepts. Keep `"restore_key_services": true`.
   - A first `README.md` with the model table (step 8 completes it), then
     `uv run pytest tests/test_profiles_catalog.py -q`, which loads every profile.

**The key services go in `remap.conf`,** so the engine restores them and `check` sees them:

```
secure  enabled_accessibility_services  com.gathin.tvhome/.HomeKeyService   # remote buttons → apps and inputs
secure  accessibility_enabled           1
```

Add `com.gathin.tvhome/.InputKeyService`, separated by `:`, when the model's Input or brand button needs it (the
cleanyourtv device notes say so). If the TV later shows the same services written differently
(`adb shell settings get secure enabled_accessibility_services`), copy its exact text into `remap.conf`.

**Nothing of the household goes in the profile:** no names, city, Wi-Fi networks, accounts, IP addresses (write
`<tv-ip>`) or serial numbers. A profile describes the model, and it is published.

## 3. The questionnaire: one message, every question

Only the questions that apply to this TV (no live TV on a stick; on Fire OS the voice assistant is Alexa). Number
them, give each its default, and end with: "Reply «all default», or only the numbers you want different."

1. **Apps and dock:** which apps they use, which go on the dock and in what order. Default: live TV first, then the
   streaming apps they use, most used first.
2. **Apps from the catalog** (`apps/catalog.json`: list each one with its description). Default: none.
3. **Google Assistant and voice search:** remove (default; frees memory and CPU, but the mic button, voice search and
   dictation stop working) or keep.
4. **Stock home screen:** replace it with the clean home (default: no ads or suggestions, their apps in their order,
   clock and weather) or keep it.
5. **Screensaver:** the clean home's clock (default) or the stock one.
6. **Private DNS that blocks ads and trackers on the whole TV:** ControlD p2 (default, measured from the TV first),
   dns.google (no blocking) or none.
7. **The manufacturer's app updater:** remove (default) or keep. While it stays, every update re-enables what was
   disabled (drift) and the clean-up has to be run again. Without it, the manufacturer's apps stay at their version;
   the firmware still updates.
8. **Smart home:** none (default), Smart Life / Tuya (`docs/guides/home-automation.md`) or Home Assistant
   (`docs/guides/home-assistant.md`).
9. **Terrestrial channels** (`docs/guides/channels.md`): tune, sort, or leave them as they are (default). If sorted:
   UHD first if the TV supports it, HD first otherwise (default), or their own order.
10. **HDMI-CEC** for a device on HDMI (a set-top box, a console): the TV turns on and switches to its input when the
    device powers on, the TV remote controls it, and both switch off together. Default: all three, where the TV and
    the device support it.
11. **Free remote buttons:** which app goes on each. Default: every app button keeps its app, and a button the
    clean-up leaves without a job opens their most used app.
12. **When we finish:** close ADB (default; nothing stops working), or close it and leave Remote Access on the home
    screen, so that someone at the TV can reopen it with two OK presses when this computer has to update the TV.

Then adjust the profile to the answers:

- What they do not want leaves the profile or becomes `# KEEP <package>   # why`.
- 1 and 11 → `launcher/config.json` (`dock_apps`, `live_tv_package`, `live_tv_input_id`, `app_labels`,
  `launch_actions`, `app_keys`; the profiles here show each one) and, where the firmware reads buttons from settings,
  `remap.conf`. Find a button's code with the real remote, as the profile READMEs explain (the person presses it while
  `adb shell timeout 15 getevent -l` runs). `adb shell input keyevent` skips the accessibility services, so it cannot
  test these buttons.
- 2 → `apps.conf`, one id per line.
- 4 refused → no `launcher/` in a new profile (and no clock screensaver or key services).
- 5 → `secure screensaver_components com.gathin.tvhome/.ClockDream` and
  `secure screensaver_default_component com.gathin.tvhome/.ClockDream` in `settings.conf`, and the stock screensaver
  in `packages.caution`.
- 6 → measure from the TV first (`adb shell ping -c 10 p2.freedns.controld.com`, then `dns.google`), then
  `global private_dns_mode hostname` and `global private_dns_specifier <host>` in `settings.conf`, with the figures in
  the comment. Once applied, `adb shell ping -c 3 www.google.com` must answer.
- 8 → follow the guide; the household's data stays out of the repo.
- 9 → follow the guide; a channel list never goes into the repo (it gives away the region).
- 10 → see first what the TV finds (`adb shell dumpsys hdmi_control`), then `global hdmi_control_enabled 1`,
  `global hdmi_control_auto_wakeup_enabled 1` and `global hdmi_control_auto_device_off_enabled 1`, as answered.
- 12 → for step 9; with Remote Access, `io.github.maxhayim.remoteaccess` stays out of `hidden_apps`.

## 4. Measure before

The TV idle at its home screen, nothing playing. Twice, a few minutes apart, gives steadier figures:

```powershell
<refresh>; uv run run.py measure --profile <profile>
```

## 5. Apply

1. The plan. Summarise it for the person (how many packages, which settings, what each costs) and get one go:

   ```powershell
   <refresh>; uv run run.py engine --profile <profile> --action all --include-caution --dry-run
   ```

   A `… is not on this TV; skipped` line (`… no está en esta TV; se omite`) on a profile made in step 2 from this
   TV's own package list is a typo in the profile: fix the profile before the go, never ignore it.

2. Right after the go, the clean home (skip it if question 4 was refused). It goes first so that the key services
   and the clock screensaver the engine sets exist when it sets them. On the first install the stock home in front is
   accepted. The first build takes several minutes:

   ```powershell
   <refresh>; uv run run.py launcher --profile <profile>
   ```

3. The engine, with the plan the person agreed to:

   ```powershell
   <refresh>; uv run run.py engine --profile <profile> --action all --include-caution
   ```

4. On Android TV and Google TV, disable the stock home last. Its first-boot wizard (`setupwraith` on Google TV) must
   already be disabled by the engine in step 3, while the stock home was still enabled: without the stock home, the
   wizard claims Home. Follow the model's README if it has its own order (for a new Google TV, the Xiaomi one).
   Disabling the stock home hands Home to the clean home, and the second command must then show `com.gathin.tvhome`.
   The stock home is the package step 2 showed as Home (`com.google.android.apps.tv.launcherx` on Google TV).

   ```powershell
   <refresh>; adb -s $env:TV_SERIAL shell pm disable-user --user 0 <stock-home-package>; adb -s $env:TV_SERIAL shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME
   ```

   In the profile, the stock home stays a commented line (`# <package>   # disable after the launcher`): the engine
   disables a whole list in one pass, and the stock home has to go after the wizard and after the clean home. The
   README says how to bring it back (`pm enable`, then `cmd package set-home-activity`). Fire OS keeps Amazon's home
   and redirects it (`stock_home_redirect` in `config.json`).

5. The catalog apps. Exit 0 ok; 1 failure (read it: the network, or a package or an author's key that does not match
   the catalog, which is never worked around); 2 bad profile; 3 wrong TV.

   ```powershell
   <refresh>; uv run run.py apps --profile <profile>
   ```

6. For the person, numbered: try Wi-Fi, each HDMI input, live TV, the sound, the remote and its buttons, their apps
   and casting. If something broke, `uv run run.py engine --profile <profile> --action rollback --from <run>` (with
   the stock home back first, as in step 9, if that run disabled the first-boot wizard), and that package becomes
   `# KEEP` with the reason.

## 6. Measure after

After a few minutes idle at the home screen. `results` writes `profiles/<profile>/results.md`, figures only:

```powershell
<refresh>; uv run run.py measure --profile <profile>; uv run run.py results --profile <profile>
```

## 7. Check

```powershell
<refresh>; uv run run.py check --profile <profile> --include-caution
```

✓ is done, ✗ is missing (or could not be read), i is information. It exits 0 only without ✗. Fix each ✗ (usually
the engine, `launcher` or `apps` again) and check again. A ✗ that cannot be fixed is explained to the person and
written in the profile README. An `i … is not on this TV` line on a profile made in step 2 from this TV's own
package list is a typo in the profile, not information: fix the profile and check again.

Then the cold reboot, because everything has to come back on its own. For the person:

1. Unplug the TV from the wall.
2. Wait 30 seconds, plug it back in and turn it on with the remote.
3. Leave it on the home screen and say so.

Retry `<refresh>; adb connect $env:TV_SERIAL` until it answers, wait for `<refresh>; adb -s $env:TV_SERIAL shell
getprop sys.boot_completed` to give `1`, and run `check` again, until there is no ✗. Only then is the TV done.

## 8. Publish the profile

A new profile, or real fixes to one, go to Tuned TV in a branch `tele/<profile>` with a pull request.

1. The README: `profiles/<profile>/README.md` (English) and `README.es.md`, like
   `profiles/xiaomi-mitv-mosr4-mt5867/`: the model table, what it does and what it costs, the results, the remote
   buttons, the clean home's order, good to know, and how to use and undo it. Undoing includes a "back to the stock
   home" block like the Xiaomi one: `pm enable` of the stock home (and of the first-boot wizard, if the profile
   disables it), then `cmd package set-home-activity --user 0 <the activity step 2 showed as Home>`. A new model
   also gets its row in "Tested models" in `README.md` and `README.es.md`, with the `results.md` figures.
2. Nothing of the household: read the diff looking for names, city, Wi-Fi, accounts, IP addresses and serials. Then
   the branch and the files, and both checks must be clean. The privacy detector reads only what git tracks, so it
   runs after `git add`:

   ```powershell
   <refresh>; git switch -c tele/<profile>; git add profiles/<profile> README.md README.es.md; uv run pytest -q; uv run python -m tvopt.core.privacy
   ```

3. Note whether this computer already had a GitHub login (`gh auth status`, `cmdkey /list | Select-String github`):
   whatever was there before stays at the end. If `gh` is missing: `winget install -e --id GitHub.cli`. For the
   person:
   1. Open PowerShell in this folder and run `gh auth login --hostname github.com --git-protocol https --web`.
   2. Answer Yes to "Authenticate Git with your GitHub credentials?", copy the code it shows and sign in, in the
      browser, with the account that opens the pull request.
   3. Say so when it shows "Logged in".
4. Commit with that account's noreply address, set in this repo only, and open the pull request:

   ```powershell
   <refresh>; $u = gh api user | ConvertFrom-Json; git config user.name $u.login; git config user.email "$($u.id)+$($u.login)@users.noreply.github.com"
   git commit -m "Profile: <model>"
   git push -u origin tele/<profile>
   gh pr create --base main --title "Profile: <model>" --body "<what it does, results, checks run, what is left>"
   ```

   If the push is refused (no write access): `gh repo fork --remote`, push the branch to the fork, and `gh pr create`
   from there. Give the person the pull request link.

## 9. Close

1. ADB, as answered in question 12. The last `connect` must fail; if it still connects, the person turns debugging off
   in Developer options (numbered steps from the guide).

   ```powershell
   <refresh>; adb -s $env:TV_SERIAL shell settings put global adb_wifi_enabled 0; adb -s $env:TV_SERIAL shell settings put global adb_enabled 0; adb disconnect; adb connect $env:TV_SERIAL
   ```

2. The GitHub session leaves this computer (only what this session added). If `gh auth logout` asks which account,
   add `--user <login>`. Run the block as one command, with `<refresh>;`: `gh` and Git may have been installed during
   this session, and a new shell only finds them after it.

   ```powershell
   <refresh>; gh auth logout --hostname github.com
   "protocol=https`nhost=github.com`n" | git credential-manager erase
   git config --unset user.name; git config --unset user.email
   git config --global --unset-all credential.https://github.com.helper; git config --global --unset-all credential.https://gist.github.com.helper
   gh auth status; cmdkey /list | Select-String github
   ```

   The last two must show no GitHub login. An error like "gh is not recognized" (or the same for `git` or
   `git-credential-manager`) means the tool is not on PATH, not that there is no session: nothing was signed out.
   Refresh (or use the full path, under `C:\Program Files\GitHub CLI` and `C:\Program Files\Git`) and run the block
   again, until `gh auth status` itself says it is not logged in to any host. On macOS and Linux, instead of the
   second line: `printf 'protocol=https\nhost=github.com\n\n' | git credential reject`.
3. A short summary for the person: what was done, the check result, the `results.md` figures, the pull request and
   what is left. Then, apart and numbered, what is theirs to do:
   1. Log out of Claude on this computer (`/logout` in Claude Code; in the app, the account menu → Log out).
   2. Keep this folder and a copy of `~/.android/debug.keystore`. The folder has the undo backups
      (`~/.tv-opt/devices/`), and the key is the only one that can update the clean home on this TV.
   3. Whatever the questionnaire left for them (the weather city in the home screen, the smart home sign-in, the
      channel order on the TV…).
   4. Later, to update: in this folder, `git pull` and "set up this TV" again. To undo everything, first the stock
      home, with the "back to the stock home" block of `profiles/<profile>/README.md`: `pm enable` alone can leave
      the clean home as Home, so the block also hands Home back with `cmd package set-home-activity`. The stock home
      was disabled by hand, so the engine's rollback does not bring it back, and the rollback re-enables the
      first-boot wizard, which would take Home without it. Then the engine:
      `uv run run.py engine --profile <profile> --action rollback --all`.

## When something fails

| Symptom | What to do |
|---|---|
| `unauthorized` | The person accepts the prompt on the TV (it comes back after days without use). |
| `connection refused` | Debugging is off, the IP changed, or the TV rebooted with wireless debugging (new port). |
| Engine exit 3 | The profile does not match this TV: check `MATCH_PROP` and `MATCH_VALUE`. |
| Engine exit 4 | Verification failed: the TV does not hold some values the run set (each `Verificación:` line names the key, what the TV has and what was expected). Everything else is applied, and a backup exists. Do not roll back on reflex: usually the firmware keeps a value in another form or refuses it. Copy the TV's exact value into the profile, or take out the line it refuses, and run the engine again. Roll back (`--action rollback`, stock home first as in step 9) only if the TV misbehaves. |
| `launcher` or `apps` keeps waiting | Something is in front: the person presses Home and leaves the remote alone. |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` from `launcher` | The clean home was signed on another computer: see the signing key in step 1. |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` from `apps` | The TV already has that app, installed earlier from elsewhere and signed with another key. Installing the catalog one means uninstalling it first, which deletes its data (sign-ins, settings, lists): explain that and uninstall only if the person decides so (`<refresh>; adb -s $env:TV_SERIAL uninstall <package>`, then `apps` again). Never on your own, never on reflex. |
| `INSTALL_FAILED_VERSION_DOWNGRADE` | A newer version of that app is already on the TV: leave it (`check` counts it as installed). `apps` stops at the first failure, so run it again with only the other ids: `<refresh>; uv run run.py apps --profile <profile> <id> …`. |
| A ✗ comes back after the reboot | Something resets it at boot: find what and fix it in the profile; never just re-apply and stop. |
