# JVC Android TV · Vestel BODRUM · MediaTek m7332

[English](README.md)

| | |
|---|---|
| Marca | JVC (fabricada por Vestel) |
| Modelo | `ro.product.model` = `Android TV` (genérico); producto/placa `BODRUM`, dispositivo `finch` |
| Chip | MediaTek m7332 (`ro.board.platform`) |
| Sistema | Android TV 11 (inicio clásico de Android TV, `com.google.android.tvlauncher`), build `RTM5.220609.142` |
| ABI · RAM · panel | armeabi-v7a · 1,4 GB · 1920×1080 |
| Mando | Infrarrojos (`MStar Smart TV IR Receiver`) |
| Identificación | `ro.oem.key1` = `ATV00004322` |
| TDT | `com.mediatek.wwtv.tvcenter`, sintonizador `com.mediatek.tvinput/.tuner.TunerInputService/HW0` |

Misma plataforma Vestel que `prosonic-bodrum-finch` (la misma placa BODRUM/finch), `jvc-android-tv-menlo` y
`daewoo-50dm62ua-finch` de cleanyourtv, cuyas listas probadas son la base de este perfil.

## Qué hace y qué cuesta

- **Fuera telemetría y anuncios:** el informador y el «acelerador» de Vestel, el instalador automático de apps de
  partners, la atribución de partners y los comentarios a Google.
- **Fuera apps de sistema sin uso:** Play Películas, Play Juegos, TalkBack, calendario, impresión, copias de seguridad,
  cuñas de pruebas y Secure Element.
- **Nivel precaución (`--include-caution`):** Asistente de Google y búsqueda por voz (el botón del micro deja de
  funcionar), la voz de Google, el salvapantallas Backdrop, YouTube Music, Netflix, el manual electrónico de Vestel,
  las recomendaciones del inicio de serie y el emparejamiento de mandos Bluetooth de MediaTek (`com.mediatek.autopair`:
  el mando de serie es de infrarrojos; ya no se puede emparejar uno Bluetooth).
- **Ajustes:** animaciones de ventanas y transiciones a 0,25, el reloj del inicio limpio como salvapantallas y DNS
  privado con bloqueo de anuncios y rastreadores (ControlD p2).
- **Permisos:** Prime Video, YouTube y las demás apps de streaming sin trabajo en segundo plano, así que ya no arrancan solas
  al encender. Al pulsarlas abren igual.
- **Menos registro:** el servicio de TV de MediaTek escribía ~93 líneas por segundo de depuración del modo de vídeo; a
  solo avisos.
- **Inicio limpio** con una foto de fondo al día, el tiempo, Remote Access y el complemento de domótica.

Se quedan a propósito: `fusion.android.tv.demo` (el botón Input), `com.mediatek.android.leanbacklauncher.partnercustomizer`
(sin él, `com.mediatek.tv.service` entra en bucle al arrancar), `com.mediatek.wwtv.mediaplayer` (deshabilitado,
`com.vestel.tv.service` lo sondea cada 4,5 s), `com.google.android.tungsten.setupwraith` (puede ser el dueño del wifi
guardado; en este firmware no reclama Inicio), Chromecast y el actualizador del firmware del mando.

## Conviene saber

- **1,4 GB es justo.** En el primer arranque en frío tras la limpieza, la presión de memoria llegó al 50 % y el inicio
  limpio se colgó (ANR) al cargar su foto de fondo y la del reloj mientras Prime Video, YouTube y el Play Store
  arrancaban solos. Con el fondo liso y esas apps sin trabajo en segundo plano, el siguiente arranque en frío tuvo una
  sola muerte por falta de memoria en lugar de diez, y ningún cuelgue. La foto volvió después, una al día
  (`wallpaper_rotation_minutes` 1440); las cifras de results.md son de antes.
- **`animator_duration_scale` no se toca:** `com.mediatek.tv.service` (`BootupReceiver`) vuelve a escribir `0.6` en cada
  arranque desde su propia configuración, y sin root no se cambia.
- **No hay actualizador de apps del fabricante** en este firmware: las actualizaciones del sistema están en Ajustes.
- **Sin capturas con la TDT en pantalla** (`screencap` da un archivo vacío). `uiautomator dump` sí lee los menús de la
  app de TV.
- **Orden de canales:** ADB no puede escribir la lista de canales. El editor de la app de TV (lista de canales → botón
  rojo → *Movimiento de canal*) se maneja por ADB: OK marca un canal, en la fila de destino el botón azul y *Sí* lo
  mueven ahí; rojo y verde pasan de 10 en 10.
- **`com.google.android.tv.remote.service`** (el móvil como mando) se queda: está en `lib/protected.list`.

## Inicio limpio

Dock: la TDT y las apps de streaming que se usan, en `launcher/config.json`. Remote Access se ve en la biblioteca de
apps (no está en `hidden_apps`), para que alguien delante de la tele reabra la depuración por red con dos OK.

## Resultados

Ver [results.md](results.md).

## Uso y deshacer

```powershell
uv run run.py engine --profile jvc-bodrum-m7332 --action all --include-caution --dry-run   # el plan
uv run run.py launcher --profile jvc-bodrum-m7332
uv run run.py engine --profile jvc-bodrum-m7332 --action all --include-caution
adb shell pm disable-user --user 0 com.google.android.tvlauncher   # el inicio de serie, lo último
uv run run.py check --profile jvc-bodrum-m7332 --include-caution
```

Primero volver al inicio de serie y después el rollback del motor:

```powershell
adb shell pm enable com.google.android.tvlauncher
adb shell cmd package set-home-activity --user 0 com.google.android.tvlauncher/.MainActivity
uv run run.py engine --profile jvc-bodrum-m7332 --action rollback --all
```
