# Xiaomi Mi TV P1 / Q1 (croods) · MediaTek m7632

[English](README.md)

| | |
|---|---|
| Identificador (`MATCH_PROP`) | `ro.product.model = MiTV-MOOQ0` |
| Producto / dispositivo | `croods` |
| Chip | `m7632` (`ro.board.platform`) |
| Sistema | Android TV 10 (SDK 29), build `QTG3.200305.006`, firmware 5135 |
| Memoria | 1,8 GB de RAM |
| ABI | `armeabi-v7a` |
| Conexión | ADB por wifi, puerto 5555 ([guía de Android TV](../../docs/guides/android-tv.es.md)) |
| Probado | 31 de diciembre de 2026, en una tele |

## Qué hace este perfil

- **Quita** la analítica de Xiaomi, PatchWall, Xiaomi TV+, los canales y promociones de Xiaomi, el instalador de apps de
  partners, la demo de tienda, TV Manager, el puente con Alexa, Play Juegos, Play Películas, TalkBack, el calendario y la
  cola de impresión (`packages.remove`).
- **Con `aggressive`**, también el Asistente y la voz de Google (sin búsqueda por voz ni dictado), las recomendaciones
  del inicio de serie, los dos salvapantallas de serie, Mi Music y la galería de Xiaomi (`packages.caution`).
- **Se quedan** Chromecast, la TDT, los HDMI, los reproductores de USB, el actualizador y el emparejamiento del mando
  Bluetooth.
- **Ajustes:** animaciones más rápidas, sin buscar redes wifi de fondo, sin informes de errores, fuera del programa de
  experiencia de usuario de Xiaomi, el reloj del launcher como salvapantallas y un DNS privado con la lista HaGeZi
  Ultimate, que bloquea anuncios y rastreadores.
- **Permisos (`appops.conf`):** las apps que se ponían en marcha solas no trabajan hasta que alguien las abre. Spotify y
  YouTube Music quedan fuera para que sigan sonando. Google Meet ya no avisa de las llamadas si está cerrada.

## Resultados

En [`results.md`](results.md): el intercambio en uso baja de 400 MB, lleno del todo, a 101 MB, y la memoria disponible
sube de 348 a 938 MB. Con 1,8 GB de RAM, el intercambio lleno es la causa probable de que fuera lenta.

> **La comparación no es equivalente.** La medida de antes tenía una entrada HDMI en pantalla, no el inicio, así que parte
> de la bajada de CPU (del 38,2 % al 4,0 %) puede venir de ahí.

**Sin probar:** los botones del mando (Fuente, Netflix, Prime Video, el volumen mantenido) y enviar vídeo desde el móvil.

## Conviene saber

- **La TDT no se puede quitar:** `com.mediatek.wwtv.tvcenter` es también la ventana de todos los HDMI. Es la primera ficha
  de la barra, como TDT (la antena); los HDMI están en el menú de entradas.
- **La prueba de fábrica se ofrece como inicio** (`com.duokan.factorytest`), así que se deshabilita antes que el de serie.
- **El botón Fuente del mando** abría un panel del inicio de serie. `InputKeyService` abre en su lugar el menú de entradas
  del inicio limpio, con `volume_pauses_filter` para que el volumen mantenido siga repitiendo (notas de cleanyourtv).
- **HbbTV se apaga con el mando:** el ajuste global `hbbtv_support` no lo cambia. Está en TDT → botón de ajustes o
  `am start -a mitv.action.launch.livetv.settings` → *Ajustes HbbTV* → *Soporte HbbTV* y *No rastrear*.
- **Orden de los canales:** TDT → `KEYCODE_SETTINGS` → *Editar canales* → *Mover canal*. OK coge el canal, las flechas
  lo llevan, OK lo suelta y los demás se corren un puesto. `uiautomator dump` lee la lista, así que se puede manejar por
  ADB. La numeración conserva los huecos de los canales borrados.
- **PatchWall tiene su propio interruptor:** *Ajustes → Preferencias del dispositivo → PatchWall → Establecer PatchWall
  como interfaz por defecto*. Se apaga a mano, igual que *Uso y diagnósticos* y el ID de publicidad de Google
  (`am start -a com.google.android.gms.settings.ADS_PRIVACY`).
- **Al encenderse vuelve a la última fuente**, no al inicio (notas de cleanyourtv).

## Uso

```bash
export TV_SERIAL=<ip-de-la-tele>:5555
uv run run.py motor --profile xiaomi-mitv-mooq0-m7632 --action all --dry-run   # el plan
uv run run.py launcher --perfil xiaomi-mitv-mooq0-m7632
uv run run.py motor --profile xiaomi-mitv-mooq0-m7632 --action all
uv run run.py stock-home off                                                    # el inicio de serie, lo último
```

## Deshacer

```bash
uv run run.py stock-home on
uv run run.py motor --profile xiaomi-mitv-mooq0-m7632 --action rollback --all
```

## Créditos

Notas y lista de partida: [cleanyourtv](https://github.com/Gathin23/cleanyourtv) (MIT), `examples/xiaomi-mitv-mooq0`.
