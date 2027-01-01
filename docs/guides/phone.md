# From an Android phone, without a computer

[Español](phone.es.md) · [Back to the README](../../README.md)

> [!WARNING]
> **Not tried on a TV yet.** Each piece works on its own (the phone's Linux, Claude Code in it, ADB over Wi-Fi), but
> nobody has set up a whole TV this way with Tuned TV. Have a computer at hand the first time.

Recent Pixels carry a real Linux inside (Android's *Linux development environment*), seen working with Claude Code on a
Pixel 6 and a Pixel 10 Pro. Your account and your sign-ins stay on your phone: nothing is installed on anyone's
computer. It needs the phone on the **same Wi-Fi as the TV**.

## Once, at home

1. Settings → About phone → press **Build number** 7 times.
2. Settings → System → Developer options → **Linux development environment** → on. If it is not there, this phone cannot
   do it.
3. Open the **Terminal** app and let it download (several hundred megabytes: use Wi-Fi).
4. In its settings (the gear) → Advanced, raise the **memory** to 4 GB if it lets you.
5. Type this, line by line. Pasting several lines at once breaks:
   ```bash
   sudo apt update
   sudo apt install -y git adb
   curl -fsSL https://claude.ai/install.sh | bash
   export PATH="$HOME/.local/bin:$PATH"
   claude
   ```
6. Sign in. If the browser shows a network error, pull down the notifications and accept the **port** Android asks about.

`adb` comes from Debian on purpose: Google publishes its own only for PC processors.

## With each TV

1. Terminal settings → Advanced → **Keep awake**: 2 hours. Otherwise Android may stop it with the screen off.
2. Turn on debugging on the TV: [Android TV and Google TV](android-tv.md), [Fire TV](fire-tv.md).
3. Look up the **TV's IP address** in its network settings. The phone's Linux has a network of its own, so the automatic
   search does not see the TV.
4. Open `claude` and say, with your address:
   ```
   Set up my TV with https://github.com/ignaciopd3/tuned-tv. It is at 192.0.2.10
   ```

To write from the Claude app instead of the terminal, run `claude remote-control` in the `tuned-tv` folder and open that
session in the app.

## If something fails

| What happens | Why |
|---|---|
| The TV does not answer | The phone is on mobile data, a VPN or a guest Wi-Fi |
| `adb` is missing | `sudo apt install -y adb` |
| `launcher` says it has to compile | The clean home has no ready-made build for this version, and Android's build tools do not run on a phone: do that step from a computer, or leave the stock home |
| `apt` seems stuck | It is updating by itself in the background: wait a minute |
| Everything stopped halfway | Android closed the Terminal. Open it, `claude --continue`, and say "go on": the TV carries its backups and nothing is lost |
