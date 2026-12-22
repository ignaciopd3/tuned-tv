# Xiaomi Mi Box 3 · Amlogic S905X

[English](README.md)

| | |
|---|---|
| Modelo | `ro.product.model` = `MIBOX3`, dispositivo `once` |
| Chip | Amlogic GXL (`ro.board.platform` = `gxl`) |
| Sistema | Android TV 9, build `PI.3934`, parche de seguridad 2021-07-05 |
| ABI · RAM · interfaz | armeabi-v7a · 2 GB · 1920×1080 |
| Mando | Bluetooth (`Xiaomi Remote`, 2717:32b2) |
| Cargador de arranque | Bloqueado (`ro.boot.vbmeta.device_state` = `locked`) |

Reproductor: sin entrada HDMI ni sintonizador. Parte de la lista probada `xiaomi-mi-box-3` de cleanyourtv.

## Qué hace y qué cuesta

- **Fuera telemetría y anuncios:** Mi analytics, Alphonso (rastreo publicitario), PatchWall, Mi TV+, promociones e
  instalaciones automáticas.
- **Fuera apps de sistema sin uso:** Play Películas, Play Juegos, TalkBack, cámara, calendario, impresión y copias.
- **Nivel precaución (`--include-caution`):** Asistente de Google y búsqueda por voz (sin dictado), texto a voz, las
  recomendaciones del inicio de serie, el envío de Xiaomi (Chromecast se queda), Netflix, YouTube Music y Live Channels.
- **Ajustes:** animaciones más rápidas, el reloj del inicio limpio como salvapantallas y DNS privado que bloquea
  anuncios (ControlD p2).
- **Permisos:** las apps de streaming no trabajan en segundo plano; abren igual.
- **Botón del micro:** muestra «Micrófono desactivado» (`mic_off` en `app_keys`, parche 0049).
  Android se queda con esa tecla y pide una búsqueda por voz, así que el launcher atiende esa petición. El micro de la
  pantalla de búsqueda de YouTube sigue funcionando.

Se quedan a propósito: Chromecast, el actualizador del firmware, `setupwraith` (puede ser el dueño del wifi guardado) y
Prime Video. También `com.google.android.backdrop`: el firmware lo reactiva en cada arranque.

## Conviene saber

- **La pantalla se corta en algunos monitores.** En un monitor 21:9, HDCP 2.2 se volvía a autenticar sin parar (`logcat |
  grep hdcp_tx22` → `Receiver requested reauthentication`), a 1080p60 y a 1080p50 con color de 12 bits. Lo más estable
  medido fue 1080p50 con color de 8 bits: Ajustes → Pantalla → Resolución de pantalla, modo 1080p50 y profundidad de
  color en «No». Aguantó un arranque en frío, sin cortes en los primeros 18 minutos. La causa no está confirmada; prueba
  también otro cable o puerto HDMI. ADB no tiene un ajuste para esto.
- **Sin salida 21:9.** El aparato solo ofrece modos estándar, y cambiarlo exige root.
- **`cmd package compile -m speed` no ayudó aquí:** Crunchyroll y YouTube abrían más despacio que con el
  `speed-profile` propio de Android.
- **Sin Android más nuevo:** el cargador está bloqueado y `PI.3934` es el último firmware visto.

## Resultados

Ver [results.md](results.md).

## Uso y deshacer

```powershell
uv run run.py engine --profile xiaomi-mi-box-3-s905x --action all --include-caution --dry-run   # el plan
uv run run.py launcher --profile xiaomi-mi-box-3-s905x
uv run run.py engine --profile xiaomi-mi-box-3-s905x --action all --include-caution
adb shell pm disable-user --user 0 com.google.android.tvlauncher   # el inicio de serie, lo último
uv run run.py check --profile xiaomi-mi-box-3-s905x --include-caution
```

Primero volver al inicio de serie y después el rollback del motor:

```powershell
adb shell pm enable com.google.android.tvlauncher
adb shell cmd package set-home-activity --user 0 com.google.android.tvlauncher/.MainActivity
uv run run.py engine --profile xiaomi-mi-box-3-s905x --action rollback --all
```
