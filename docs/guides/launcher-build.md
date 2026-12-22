# Building the clean home yourself

[Español](launcher-build.es.md) · [Back to the README](../../README.md)

`run.py launcher` needs this only when it has to compile: because you changed a patch, or because there is no ready-made
build for this version. Otherwise skip it. It needs JDK 17, the Android SDK (platform 34) and Git.

## JDK 17 and Git

```powershell
winget install -e --id Git.Git
winget install -e --id Microsoft.OpenJDK.17
$jdk = (Get-ChildItem 'C:\Program Files\Microsoft' -Directory -Filter 'jdk-17*' | Sort-Object Name | Select-Object -Last 1).FullName; [Environment]::SetEnvironmentVariable('JAVA_HOME', $jdk, 'User')
```

Open a new terminal afterwards.

## Android SDK

Take the current Windows link from https://developer.android.com/studio#command-line-tools-only ("Command line tools
only", `commandlinetools-win-…_latest.zip`) and run, as one command:

```powershell
$sdk = "$env:LOCALAPPDATA\Android\Sdk"; [Environment]::SetEnvironmentVariable('ANDROID_HOME', $sdk, 'User')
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

## The signing key

If there is none, create it:

```powershell
if (-not (Test-Path "$HOME\.android\debug.keystore")) { New-Item -ItemType Directory -Force "$HOME\.android" | Out-Null; & "$env:JAVA_HOME\bin\keytool.exe" -genkeypair -keystore "$HOME\.android\debug.keystore" -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US" }
```

Android only updates an app signed with the same key. A clean home you compile yourself can only be updated from this
computer, or from another one with a copy of that key: keep a copy somewhere safe. With the variable
`ANDROID_SDK_HOME` set, the key in use is `%ANDROID_SDK_HOME%\.android\debug.keystore`, not the one in your home
folder.

## Publishing a ready-made build (maintainers)

Once a build is published nobody else has to compile: any computer downloads it and checks it.

**From the computer that has the key**, which never leaves it:

```powershell
uv run python tools/release_launcher.py dist ignaciopd3/tuned-tv
```

It builds the APKs in `dist` and prints the release's name. Upload them with
`gh release create <name> dist/*.apk dist/prebuilt.json` and put that `prebuilt.json` in `launcher/`.

**Or on GitHub**, with the `launcher` workflow. Once, set it up:

1. In the repository's settings, create the environment `launcher` and allow only the branch `main`.
2. Add the secret `LAUNCHER_KEYSTORE_B64` to it: the keystore in base64. In PowerShell this leaves it on the clipboard
   (first see which key is yours, in the section above):

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$HOME\.android\debug.keystore")) | Set-Clipboard
```

Every TV that installs this build trusts that key for its updates. Keep a copy: if it is lost, those TVs can only be
updated by uninstalling the launcher, which wipes its settings.

After changing a patch: Actions → launcher → Run workflow, and commit the release's `prebuilt.json` to `launcher/`.
