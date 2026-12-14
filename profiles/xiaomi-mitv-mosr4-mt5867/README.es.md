# Xiaomi TV A 32 2025 · MiTV-MOSR4 · MediaTek MT5867 · EU

[English](README.md)

| | |
|---|---|
| Modelo | Xiaomi TV A 32 2025: 32", HD 1366×768 (panel BOE) |
| Identificador (`MATCH_PROP`) | `ro.product.model = MiTV-MOSR4` |
| Producto / dispositivo | `bigbang` / `irobot` |
| Chip | MT5867 (`ro.board.platform = mt5867`) |
| Sistema | Google TV, Android 11 (SDK 30), build `RTM5.220609.003.1585` |
| Memoria | 1,4 GB de RAM y 600 MB de intercambio: cada app residente cuenta |
| ABI | `armeabi-v7a` (32 bits: cualquier APK que instales debe tener build ARMv7) |
| Conexión | ADB por wifi, puerto 5555 ([guía de Android TV](../../docs/guides/android-tv.es.md)) |
| Probado | Diciembre de 2026 |

## Qué hace este perfil

**Deshabilita unos 17 paquetes** (`packages.remove`, más `packages.caution` con `--include-caution`). Todo se
deshabilita y se puede deshacer, salvo PatchWall (ver abajo).

- **Telemetría:** la analítica de Xiaomi (MiTVBiAnalytics) y sus estadísticas de uso (MiTVStat), «Enviar comentarios»
  de Google y la atribución de partners.
- **Anuncios y promos:** Xiaomi TV+ (canales FAST con anuncios, unos 72 MB residentes en reposo), las filas de
  contenido y la pestaña de promos de Xiaomi en el inicio de Google TV, el instalador automático de apps de partners y
  el modo demo de tienda.
- **Preinstalados sin uso:** manual electrónico, Play Juegos, Play Películas, TalkBack, sincronización del calendario,
  el inicializador de un solo uso y la cola de impresión.
- **`packages.caution`:**
  - el actualizador de apps de Xiaomi (ver «Deriva»);
  - el Asistente de Google (también el reconocimiento de voz del sistema) y la voz de Google;
  - el salvapantallas Ambient;
  - PatchWall, lo que abre el botón Xiaomi TV, más un servicio web de Xiaomi (`webcontent`);
  - el asistente del primer arranque (`setupwraith`, necesario antes de cambiar el inicio);
  - Miracast, YouTube Music y las apps de música y fotos por USB.
  - Las líneas con `# KEEP` se quedan: los actualizadores del firmware, el servicio de reposo de Xiaomi (`overseaservice`, ver «Conviene saber») y Chromecast.
- **Se quedan siempre** (`lib/protected.list`): la TV en directo y el módulo CI, las entradas y el servicio de TV de
  MediaTek, el servicio de TV de Xiaomi, los ajustes de imagen y sonido, el panel de ajustes rápidos, el emparejamiento
  del mando Bluetooth y el menú de fábrica.

**Por qué PatchWall (`com.mitv.tvhome.atv`) se desinstala para el usuario en vez de deshabilitarse:** es una app de
sistema que el actualizador de Xiaomi actualiza, y actualizar una app de sistema la vuelve a activar. Deshabilitada,
volvió tras el primer reinicio. Vuelve con `cmd package install-existing com.mitv.tvhome.atv`.

**Ajustes** (`settings.conf`): animaciones a la mitad de duración (1.0 de fábrica). El salvapantallas de reloj del
launcher y el DNS privado con bloqueo de anuncios quedan comentados, con la latencia medida desde esta tele: ControlD
p2 17,2 ms, dns.google 16,9 ms y AdGuard 46,1 ms.

**El registro del sistema ya es callado** (16 líneas en 10 s en reposo), así que `props.conf` no lleva ninguna línea.

## Resultados

En [`results.md`](results.md): con el perfil, los opcionales y el inicio limpio, el intercambio en uso baja de 408 MB a
83 MB (−326 MB) y la memoria disponible sube de 520 MB a 690 MB (+170 MB). Con 1,4 GB de RAM, el intercambio lleno era
lo que hacía ir la tele a tirones. La medida de antes es de una tele encendida desde hacía 24 h y la de después, de
justo tras un reinicio.

Una carga media de unos 50 no es un problema: son hilos de drivers de MediaTek que esperan sin usar CPU, como en la
TCL C845.

## Botones del mando

El mando Bluetooth («Xiaomi RC») envía:

| Botón | Escaneo HID | Código de Android | De fábrica |
|---|---|---|---|
| Xiaomi TV | `000c0196` (`KEY_WWW`) | 192 | `launcherx` abre PatchWall |

Sin `launcherx`, la tecla 192 nadie la atiende. Con el launcher del repo y sus servicios de teclas activos, `app_keys`
la manda a la app que quieras: `"192:<paquete.de.la.app>"`. Probado con el mando real: abre la app desde el inicio. Una
tecla simulada con `adb shell input keyevent` no pasa por los servicios de accesibilidad, así que no sirve para
probarlo.

## Inicio limpio

El launcher sustituye por completo al inicio de Google TV (`launcherx`). Los ajustes van en `launcher/config.json`:

- **Primero la TDT:** la primera ficha del dock es la antena (`com.mediatek.tvinput/.tuner.TunerInputService/HW0`).
  Abre la tele aunque la última fuente fuera un HDMI. HDMI 1 es `HW4` y HDMI 2, `HW5`.
- **Los servicios de teclas:** `InputKeyService` y `HomeKeyService` se activan a mano la primera vez (lo hacía el
  script de cleanyourtv):
  ```bash
  adb shell settings put secure enabled_accessibility_services com.gathin.tvhome/com.gathin.tvhome.InputKeyService:com.gathin.tvhome/com.gathin.tvhome.HomeKeyService
  adb shell settings put secure accessibility_enabled 1
  ```
  Con `restore_key_services`, `run.py launcher` los repone después de un cierre forzado.
- **El orden:** `run.py launcher` (en la primera instalación vale el inicio de serie delante), después `setupwraith`
  con `launcherx` todavía activo, y al final `launcherx`. Al deshabilitar `launcherx`, Home pasa al launcher;
  `cmd package set-home-activity` solo no basta mientras `launcherx` esté activo.
- **Una ficha para un aparato del HDMI** (el deco de la tele de pago, por ejemplo): `launch_actions`
  `"<paquete>=input:com.mediatek.tvinput/.hdmi.HDMIInputService/HW4"` sobre una app que no se use (aquí, el explorador
  USB `com.xiaomi.mitv.mediaexplorer`), con `app_banners` `banner_hdmi_glass` (parche 0043) y su nombre en `app_labels`.
- **Que encender el deco cambie a su HDMI** pediría CEC (`hdmi_control_auto_wakeup_enabled 1`, comentado en
  `settings.conf`) y un deco que lo conteste. Aquí no funciona: el deco de Movistar+ nunca contestó a la tele por CEC, y
  en reposo mantiene la señal HDMI, así que la tele no puede saber cuándo se enciende.
- **El tiempo:** la ciudad se elige una vez dentro del complemento (Open-Meteo, sin cuenta).

**Volver al inicio de Google:**

```bash
adb shell pm enable com.google.android.apps.tv.launcherx
adb shell pm enable com.google.android.tungsten.setupwraith
adb shell cmd package set-home-activity --user 0 com.google.android.apps.tv.launcherx/.home.HomeActivity
```

## Conviene saber

- **Deriva:** mientras el actualizador de apps de Xiaomi siga activo, lo que actualice vuelve a activarse. Vuelve a
  lanzar `--action debloat`, o quita también `com.xiaomi.mitv.updateservice` (packages.caution). El firmware sigue
  actualizándose con `com.mitv.upgrader`.
- **La luz blanca bajo el logo:** `com.mitv.overseaservice` lleva el reposo. Con él, la luz parpadea una vez al apagar la tele y se queda apagada, y vuelve a apagarse tras encenderla. Deshabilitado, la luz se queda encendida con la tele apagada e incluso después de encenderla. Los ajustes no tienen interruptor para ella en este modelo (`vendor.mitv.standbylight` viene fijado de fábrica). Al volver a habilitarlo, comprueba que su servicio funciona: `dumpsys activity services com.mitv.overseaservice`.
- **Apagar no es lo mismo que apagar:** una pulsación corta del botón deja la tele en reposo, y el mando Bluetooth la vuelve a encender. Mantenerlo pulsado y elegir Apagar la apaga del todo (`shutdown,userrequested` en `persist.sys.boot.reason.history`), y desde ahí el mando Bluetooth no puede despertarla: el firmware no tiene ningún mando guardado para eso (`vendor.mitv.factory.wake_up_rc` está vacío).
- **El arranque en frío** tarda unos 50 s, directo al inicio limpio, y se mantiene todo (paquetes, ajustes, servicios
  de teclas, DNS privado).
- **Wifi:** las redes ocultas guardadas obligan a la tele a buscarlas sin parar. Si hay redes viejas en Ajustes →
  Red, mejor olvidarlas.

## Uso

```bash
export TV_SERIAL=<ip-de-la-tele>:5555
uv run run.py medir --perfil xiaomi-mitv-mosr4-mt5867
uv run run.py motor --profile xiaomi-mitv-mosr4-mt5867 --action all --dry-run
uv run run.py motor --profile xiaomi-mitv-mosr4-mt5867 --action all
uv run run.py launcher --perfil xiaomi-mitv-mosr4-mt5867        # opcional: el inicio limpio
uv run run.py motor --profile xiaomi-mitv-mosr4-mt5867 --action rollback --all   # vuelve a como venía
```
