# Google TV Streamer (kirkwood) · MediaTek MT8696

[English](README.md)

| | |
|---|---|
| Identificador (`MATCH_PROP`) | `ro.product.name = kirkwood` |
| Modelo | `Google TV Streamer` (2024) |
| Chip | MT8696 |
| Sistema | Google TV, Android 14 (SDK 34), build `UTTK.260317.003` |
| ABI | `armeabi-v7a` |
| Conexión | ADB por wifi, puerto 5555, con la depuración USB activada ([guía de Android TV](../../docs/guides/android-tv.es.md)) |
| Probado | 31 de diciembre de 2026, en un aparato |

## Qué hace este perfil

- **Quita** telemetría, servicios de anuncios, el instalador de apps de partners, Play Juegos, Play Películas, Health
  Connect, el calendario, TalkBack y el salvapantallas Ambient (`packages.remove`).
- **Con `aggressive`**, también el Asistente y la voz de Google: sin búsqueda por voz ni dictado (`packages.caution`).
- **Se quedan** Chromecast, el mando del móvil, las actualizaciones del sistema y el firmware del mando.
- **Ajustes:** animaciones a 0.25, sin escaneo wifi de fondo, sin informes de errores, reloj del launcher como
  salvapantallas y DNS privado con la lista HaGeZi Ultimate, que bloquea anuncios y rastreadores.
- **Permisos (`appops.conf`):** las apps de vídeo que trabajaban solas no hacen nada hasta que alguien las abre. Spotify
  queda fuera.

## Resultados

En [`results.md`](results.md): la CPU baja del 18,6 % al 5,8 % y hay 130 MB más de memoria disponible, con una medida
antes y otra después. El DNS y los límites de las apps llegaron más tarde y están sin medir.

**Sin probar:** los botones del mando (Inicio, YouTube, Netflix, el volumen mantenido), enviar vídeo desde el móvil y las
apps con el DNS HaGeZi Ultimate: solo que sus servidores responden.

## El inicio de Google se tapa, no se quita

**No uses `run.py stock-home off` en este modelo.** Según cleanyourtv, sin `launcherx` el botón Inicio pasa a
`setupwraith`, que puede reiniciar el sistema en bucle; y sin `setupwraith` falla Chromecast, porque guarda sus
credenciales. Por eso el perfil usa `stock_home_redirect`, como en Fire OS: el servicio de accesibilidad del launcher
cambia el inicio de Google por el limpio.

En Android 14 el launcher necesita el parche `0050`, que abre el inicio directamente desde ese servicio. Sin él usa una
alarma que depende de `device_config alarm_manager min_futurity`: puesto a 0 funcionaba, pero se borró solo en menos de
una hora y el inicio de Google volvió a quedarse delante, con sus anuncios.

## Conviene saber

- `key_filter` va en `false`: según cleanyourtv, con el filtro de teclas el volumen mantenido se para a los pocos pasos.
- El aviso «ADB abierto» sale mientras la depuración está activada.

## Deshacer

```bash
uv run run.py motor --action rollback --all
uv run run.py launcher --quitar
```

## Créditos

Notas y lista de partida: [cleanyourtv](https://github.com/Gathin23/cleanyourtv) (MIT),
`examples/google-tv-streamer-4k-kirkwood`.
