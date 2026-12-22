# Compilar el inicio limpio tú mismo

[English](launcher-build.md) · [Volver al README](../../README.es.md)

`run.py launcher` solo lo necesita cuando tiene que compilar: porque has cambiado un parche o porque no hay una versión
ya compilada. Si no, sáltatelo. Hacen falta JDK 17, el SDK de Android (plataforma 34) y Git.

## JDK 17 y Git

```powershell
winget install -e --id Git.Git
winget install -e --id Microsoft.OpenJDK.17
$jdk = (Get-ChildItem 'C:\Program Files\Microsoft' -Directory -Filter 'jdk-17*' | Sort-Object Name | Select-Object -Last 1).FullName; [Environment]::SetEnvironmentVariable('JAVA_HOME', $jdk, 'User')
```

Después, abre una terminal nueva.

## SDK de Android

Copia el enlace actual de Windows de https://developer.android.com/studio#command-line-tools-only («Command line tools
only», `commandlinetools-win-…_latest.zip`) y ejecuta, como una sola orden:

```powershell
$sdk = "$env:LOCALAPPDATA\Android\Sdk"; [Environment]::SetEnvironmentVariable('ANDROID_HOME', $sdk, 'User')
Invoke-WebRequest '<link>' -OutFile "$env:TEMP\cmdline-tools.zip"
Expand-Archive "$env:TEMP\cmdline-tools.zip" "$env:TEMP\cmdline-tools" -Force
New-Item -ItemType Directory -Force "$sdk\cmdline-tools" | Out-Null
Move-Item "$env:TEMP\cmdline-tools\cmdline-tools" "$sdk\cmdline-tools\latest"
1..20 | ForEach-Object { 'y' } | & "$sdk\cmdline-tools\latest\bin\sdkmanager.bat" --licenses
& "$sdk\cmdline-tools\latest\bin\sdkmanager.bat" "platforms;android-34" "build-tools;34.0.0"
```

En macOS y Linux:

```bash
brew install git uv openjdk@17 && brew install --cask android-platform-tools android-commandlinetools   # macOS
sudo apt install git adb openjdk-17-jdk && curl -LsSf https://astral.sh/uv/install.sh | sh             # Debian, Ubuntu
sdkmanager "platforms;android-34" "build-tools;34.0.0"     # on Linux, the command-line tools from the link above
# then export JAVA_HOME (the JDK 17 folder) and ANDROID_HOME (the SDK folder) in the shell profile
```

## La clave de firma

Si no hay ninguna, créala:

```powershell
if (-not (Test-Path "$HOME\.android\debug.keystore")) { New-Item -ItemType Directory -Force "$HOME\.android" | Out-Null; & "$env:JAVA_HOME\bin\keytool.exe" -genkeypair -keystore "$HOME\.android\debug.keystore" -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US" }
```

Android solo actualiza una app firmada con la misma clave. Un inicio limpio compilado por ti solo se puede actualizar
desde este ordenador, o desde otro que tenga una copia de `~/.android/debug.keystore`: guarda una copia.
