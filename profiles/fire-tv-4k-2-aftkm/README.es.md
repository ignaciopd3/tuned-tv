# Fire TV Stick 4K (2.ª generación, 2023) · AFTKM

[English](README.md)

| | |
|---|---|
| Modelo | AFTKM «karat» (`ro.product.model`) |
| Sistema | Fire OS 8.1.8.6 (RS8186/3977), basado en Android 11 (SDK 30) |
| Chip | MediaTek MT8696, 4 núcleos, 32 bits (`armeabi-v7a`) |
| Memoria | 1,7 GB |
| Conexión | ADB por Wi-Fi, puerto 5555 ([guía de Fire TV](../../docs/guides/fire-tv.es.md)) |
| Probado | Diciembre de 2026, en un stick |

## Qué hace este perfil

- **Deshabilita 66 paquetes**, 38 en `packages.remove` (anuncios, ACR, telemetría, demos) y 28 en `packages.caution`
  (Alexa, las apps de Amazon, su salvapantallas y el actualizador forzado). No desinstala nada.
- **Sin trabajo en segundo plano** para ocho paquetes que Amazon protege (`appops.conf`), entre ellos el actualizador.
- **Ajustes:** seguimiento publicitario limitado, sin envío de datos de uso, sin avisos emergentes, DNS privado que
  bloquea anuncios y animaciones de ventana más rápidas. La pantalla pasa a reposo a los 20 minutos.
- **Inicio limpio** encima del de Amazon, que no se puede quitar: al abrir el de Amazon o pulsar Inicio desde una app,
  medio segundo después ya estaba el limpio.

**Lo que cuesta:** el botón del micro no hace nada y Fire OS deja de forzar actualizaciones, también las de seguridad.

**Al reiniciar**, el inicio limpio sale solo. Android 11 no deja abrir una pantalla a una app que no tiene nada visible,
y este stick arranca despacio, así que el launcher espera a que se pinte su cortina y sigue mirando hasta estar delante.
El inicio de Amazon sigue funcionando por debajo: sin root se puede tapar, no quitar. A veces Android rechaza el cambio
del inicio de Amazon al limpio, así que el launcher lo vuelve a pedir mientras el de Amazon siga delante.

## Actualizaciones del sistema

Otro AFTKM que se actualizó con paquetes deshabilitados no pudo abrir Ajustes ni casi ninguna app hasta restaurarlos
(cleanyourtv #2950). Por eso `update_warning`, en `launcher/config.json`, pone un aviso encima de las pantallas del
actualizador, con «No actualizar» elegido, y el inicio lo dice una vez si una actualización llegó a entrar.

Avisa, no bloquea. Una actualización que se instale sin pantalla solo se nota después, y *Configuración → Mi Fire TV →
Acerca de → Buscar actualizaciones* es de Ajustes, no del actualizador, así que no queda cubierto. El aviso se probó con
otra app haciendo de actualizador: Fire OS no deja abrir las pantallas reales por ADB.

## Lo que no se toca a propósito

- `com.amazon.vizzini`, el servicio de voz de Alexa, sigue en marcha (unos 35 MB): está en `lib/protected.list`, porque
  al deshabilitarlo puede quedar en pantalla una ventana que no se cierra.
- `com.amazon.ftvspatial`: sin él, el menú lateral del inicio de Amazon dejó de funcionar en 8.1.8.6.
- `com.amazon.imp`: sospechoso de un inicio de Amazon en negro en un AFTKRT.
- `animator_duration_scale`: a 0.5, el menú lateral se cierra sin abrir nada.
- El salvapantallas del sistema está apagado: Fire OS cierra a la fuerza la app que lo da. El inicio limpio pone su
  propio reloj a los 3 minutos.

## Límites conocidos

- **La Appstore enseña el menú y los anuncios de Amazon.** En 8.1.8.6 la tienda es una pestaña del inicio de Amazon. Su
  icono abre esa pestaña, y con Inicio, o con Atrás hasta que no quede nada que cerrar, se vuelve al inicio limpio.
- **La CPU en reposo no ha bajado** (5,4 % antes, 6,2 % después); lo que más gasta es el servicio de sonido de Amazon,
  antes y después.

## Uso

```bash
export TV_SERIAL=<ip-de-la-tele>:5555
uv run run.py launcher --profile fire-tv-4k-2-aftkm
uv run run.py engine --profile fire-tv-4k-2-aftkm --action all --include-caution --dry-run
uv run run.py engine --profile fire-tv-4k-2-aftkm --action all --include-caution
uv run run.py check --profile fire-tv-4k-2-aftkm --include-caution
uv run run.py engine --profile fire-tv-4k-2-aftkm --action rollback --all   # como vino de fábrica
```

Los resultados están en [`results.md`](results.md).

## Créditos

Listas de paquetes, ajustes de privacidad y avisos adaptados de [dumbtv](https://github.com/humblemuzzu/dumbtv) (MIT;
catálogo de dispositivos CC BY-SA 4.0) y [cleanyourtv](https://github.com/Gathin23/cleanyourtv).
