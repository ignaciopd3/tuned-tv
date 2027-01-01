# When something fails

| Symptom | What to do |
|---|---|
| `scan` finds nothing | The TV is on and on the same network, not a guest one. Otherwise its settings show the IP: `detect --serial <ip>`. On a phone it is always so: its Linux has a network of its own. |
| `unauthorized` | The person accepts the prompt on the TV (it comes back after days without use). |
| `connection refused` | Debugging is off, the IP changed, or the TV rebooted with wireless debugging, which changes port (`run.py adb mdns services` shows it). |
| Only pairing with a code | `run.py adb pair <ip>:<pairing port> <code>`, then `run.py detect --serial <ip>:<port>`. |
| Engine or `launcher` exit 3 | The profile is not for this TV, or is the one of the last TV: run `detect` again. |
| Engine exit 4 | The TV does not hold some values: each `Verificación:` line names the key, what it has and what was expected. The rest is applied, with its backup. Usually the firmware writes the value another way or refuses it: copy the TV's exact value into the profile or take the line out, and run again. Roll back only if the TV misbehaves. |
| `launcher` or `apps` keeps waiting | Something is in front: press Home and leave the remote alone. |
| `launcher` says it has to compile | [docs/guides/launcher-build.md](../../../docs/guides/launcher-build.md). |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` from `launcher` | The clean home on the TV was signed with another key: either bring that computer's key ([where it is](../../../docs/guides/launcher-build.md#the-signing-key)) or, if the person agrees, replace it: `stock-home on`, `launcher --remove`, `launcher`, `stock-home off`. The dock and theme come back from the TV's copy; what was set on the clean home itself is lost. |
| The same from `apps` | That app came from elsewhere. Installing the catalog one means uninstalling it, with its sign-ins and data: explain it, and do it only if the person says so. |
| `service name too long` | The `adb` in use is too old. Without `ADB` or `TVOPT_ADB` set, `run.py setup` downloads a current one. |
| A removed app is back | The maker's updater enabled it again. `check` names it; run the engine again. |
| The person gets a shock from a cable or a connector | Stop: nobody touches it again. TV and strip unplugged from the wall. One dry snap, as with a lift button, is usually static; a tingle that lasts while touching, or one that repeats, needs an electrician before the TV is used. |
| `INSTALL_FAILED_VERSION_DOWNGRADE` | A newer version is already there: leave it, and install the others with `run.py apps <id> …`. |
| No internet after the DNS | `run.py choose --dns no`, then `run.py adb shell settings put global private_dns_mode opportunistic`. |
| The engine says the setup wizard saved the Wi-Fi (`rejoin_wifi`) | Android deletes an app's networks when it is disabled, and the TV would drop off. On the TV: network settings, forget the Wi-Fi, join it again. Its IP may change: `detect` again and repeat the engine. By cable it does not matter. |
| `stock-home off` goes back by itself | Another app took Home, usually the first-boot wizard. The engine must disable it first (see the row above); the README gives the order. |
