# TCL Smart TV Pro (G08) · MediaTek MT9653 · EU

[English](README.md)

| | |
|---|---|
| Modelo | TCL 55C755 («Smart TV Pro», 2023, placa G08, 55", 4K) |
| Identificador (`MATCH_PROP`) | `ro.boot.client_type = TCL-EU-MT9653-S1` |
| Producto / dispositivo | `G08_4K_GB` / `G08` |
| Chip | MT9689 (`ro.board.platform = merak`) |
| Sistema | Google TV, Android 14, build `UTT2.250416.001 AU02` |
| Memoria | 2,4 GB de RAM y 900 MB de intercambio |
| ABI | `armeabi-v7a` (32 bits: cualquier APK que instales debe tener build ARMv7) |
| Conexión | ADB por la red ([guía de Android TV](../../docs/guides/android-tv.es.md)) |
| También sirve para | TCL C7L (55"), que da el mismo identificador, placa y chip |
| Probado | Diciembre de 2026 (C755) y enero de 2027 (C7L) |

## Qué hace este perfil

**Deshabilita hasta 44 paquetes:** 35 en `packages.remove` y 9 en `packages.caution`. Todo se deshabilita y se puede
deshacer; no se desinstala nada.

- **Telemetría:** el envío de registros de TCL, Safety Guard (rastreo y limpiador de apps), los comentarios de Google y
  la atribución de partners, y los servicios de anuncios de Android 14 (Privacy Sandbox, la personalización de anuncios
  en el aparato y su aprendizaje federado).
- **Anuncios y promos:** las recomendaciones de contenido de TCL, sus mensajes push, los avisos de la cuenta TCL, el
  panel «TCL Home» y lo que empuja al inicio en cada arranque, TCL Live (canales FAST con anuncios), la demo de tienda
  y el instalador automático de apps de partners.
- **Preinstalados sin uso:** manual electrónico, guía de averías, Alexa, prueba de audición, «escuchar solo» por
  Bluetooth, los WebView de TCL y de MediaTek (el sistema usa el de Google), reproductor y galería USB, MagiConnect,
  Play Juegos, Play Películas (lo comprado se ve en YouTube), TalkBack, sincronización del calendario, el inicializador
  de un solo uso, la cola de impresión y Gboard (esta tele usa el teclado de TCL).
- **El salvapantallas Ambient de Google** (unos 38 MB), sustituido por el reloj del launcher.
- **Se quedan a propósito** (`# KEEP` en `packages.caution`): Chromecast, el modo juego, el actualizador del mando, el
  panel del botón TCL y tres paquetes que esta placa necesita (ver «Conviene saber»).

**Qué cuesta cada nivel** (`run.py choose --level`), con el inicio limpio:

| Nivel | Paquetes | Qué se pierde |
|---|---|---|
| `safe` | 31 | Nada que se suela echar en falta: Alexa, la prueba de audición, «escuchar solo» y el salvapantallas Ambient |
| `moderate` | 37 | También el reproductor y la galería USB, MagiConnect, Play Juegos, Rakuten TV y YouTube Music |
| `aggressive` | 44 | También el asistente de voz y el dictado, AirPlay, Miracast y el lector de pantalla |

Con `aggressive`, `--keep voice cast` conserva la voz y AirPlay con Miracast.

**Ajustes** (`settings.conf`):

| Ajuste | Antes | Después |
|---|---|---|
| `window_animation_scale` / `transition_animation_scale` / `animator_duration_scale` | 1.0 | 0.25 |
| `wifi_scan_always_enabled` | 1 | 0 |
| `screensaver_components` / `screensaver_default_component` | el Ambient de Google | el reloj del launcher |
| `private_dns_mode` / `private_dns_specifier` | sin definir | `hostname` / `p2.freedns.controld.com` (DNS cifrado con bloqueo de anuncios y rastreadores) |

Latencia medida desde esta tele: ControlD p2 12,6 ms, dns.google 11,2 ms y AdGuard 33,1 ms.

**Permisos de apps** (`appops.conf`): el firmware de TCL no deja arrancar en segundo plano a las apps instaladas. El
perfil se lo permite al launcher y a dos de sus complementos: el tiempo y el que pasa al DNS de la red cuando el privado
cae.

## Resultados

En [`results.md`](results.md): de 166 a 148 paquetes activos, con el nivel `aggressive` y `--keep voice cast`.

> **No es un antes de verdad.** La tele ya tenía otro inicio limpio (CleanYourTV) y diez paquetes deshabilitados, el
> inicio de Google entre ellos. Desde fábrica, la bajada es mayor.
>
> **La memoria y la CPU no se pueden comparar.** La medida de antes tenía música puesta y 54 horas desde el arranque;
> las de después, la tele quieta y media hora desde un reinicio. La tabla da +148 MB de memoria disponible, −90 MB de
> intercambio y −3,7 puntos de CPU, pero el reinicio y la música por sí solos podrían explicar una parte.

## Botones del mando

Con `launcherx` (el inicio de Google) deshabilitado, los botones de apps del mando (BT_RC833) no hacen nada en este
firmware. Los atiende el `InputKeyService` del launcher, que activa `remap.conf`, con los `app_keys` de
`launcher/config.json`:

| Botón | Código | Abre |
|---|---|---|
| Netflix | 4062 | Netflix |
| YouTube | 190 | YouTube |
| Prime Video | 4099 | Prime Video |
| Ajustes | 83 | Ajustes |

Para mandar uno a otra app: `"<código>:<paquete.de.la.app>"`. Entradas, el micro y Home van solos, y el botón TCL sigue
siendo el de TCL (`com.tcl.partnercustomizer`).

## Inicio limpio

El launcher sustituye al inicio de Google TV (`launcherx`). Sus ajustes van en `launcher/config.json`:

- **Primero la TDT:** la primera ficha del dock es la antena (`com.tcl.tvinput/.TunerInputService/HW2`).
- **Reloj** tras 3 minutos quieta en el inicio, y como salvapantallas.
- **El orden importa:** el asistente de primer arranque (`setupwraith`) reclama Home cuando falta `launcherx`. Lo
  deshabilita el motor, así que `stock-home off` va después del motor.

## Conviene saber

- `com.tcl.ttvs`, `com.tcl.interactive` y `com.mediatek.backgrounddetection` se quedan, al revés que en otras TCL: en
  esta placa llevan los paneles de la TV en directo y el reposo. `com.tcl.ttvs` lleva además el actualizador del
  firmware.
- **Paquetes que vuelven:** `com.tcl.ttvs` también actualiza las apps de TCL y activa lo que actualiza. En una tele
  nueva devolvió `com.tcl.exhibit`, `com.tcl.channelplus` y `com.tcl.messagebox` alrededor de una hora después de la limpieza. El
  inicio limpio oculta lo que se quitó, así que no sale ninguna ficha, pero cuando TCL actualice sus apps pasa `check`,
  y otra vez el motor si falta algo.
- **Anuncios en el menú Source:** el `com.tcl.suspension` más nuevo añade «Apps» y «Canales gratuitos» junto a las
  entradas. Está protegido (es el botón Source) y borrar sus datos no sirve: los descarga otra vez en segundos. El
  inicio y sus fichas hacen lo mismo sin anuncios.
- **Un descodificador y el mando de la tele:** la tele solo le pasa las flechas y el OK por HDMI-CEC si aparece en
  `dumpsys hdmi_control`. Aun así decide el aparato: el de una operadora confirmaba cada tecla y las ignoraba todas.
- Por wifi, la red guardada puede ser del asistente de primer arranque (`setupwraith`), y deshabilitarlo la borraría. El
  motor lo comprueba y dice qué hacer. Esta tele iba por cable.
- La voz necesita `com.google.android.katniss` (el botón del micro) y `com.google.android.tts` (el dictado dentro de las
  apps): se conservan con `--keep voice`.
- Con el ayudante del mando activo, mantener pulsado el volumen sube un paso la primera vez; tras un toque, repite como
  siempre.
- Android 14 llama `AUTO_START` al permiso de arranque de TCL (`APP_AUTO_START` en Android 11); lo da `appops.conf`.
- Si la tele ya llevaba un cleanyourtv más nuevo o con otra firma: `stock-home on`, `launcher --remove`, `launcher`,
  `motor --action all` y `stock-home off`.
- AirPlay puede no aparecer aunque esté activo: falta la clave de Apple (`FairplayKey status = false` en `logcat`). Con
  `com.tcl.ttvs` activo, abre una vez Ajustes → Sistema → Ajustes de AirPlay y HomeKit → Apple AirPlay y HomeKit.
- Apagada, sale de la red en segundos (`tcl_sys_network_standby_enabled = 0`, así venía): ni ADB ni Wake-on-LAN la
  encienden, hace falta el mando.

## Uso

```bash
uv run run.py detect --serial <ip-de-la-tele>    # acepta el aviso en la tele
uv run run.py choose --level moderate --clean-home yes --dns yes
uv run run.py medir
uv run run.py motor --action all --dry-run       # el plan: todavía no cambia nada
uv run run.py launcher                           # el inicio limpio, antes del motor
uv run run.py motor --action all
uv run run.py stock-home off
uv run run.py comprobar
```

**Deshacerlo:**

```bash
uv run run.py stock-home on
uv run run.py motor --action rollback --all
uv run run.py launcher --remove                  # opcional: desinstala el inicio limpio y sus complementos
```

## Créditos

La lista de paquetes parte de los ejemplos G08 de [cleanyourtv](https://github.com/Gathin23/cleanyourtv) (MIT), uno de
ellos de dos teles con este mismo firmware, y del perfil de la [TCL C845](../tcl-c845-mt9615/README.es.md). El launcher
también es el de cleanyourtv. Ver el [CREDITS.md](../../CREDITS.md) de la raíz.
