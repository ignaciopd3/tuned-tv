<div align="center">

# Tuned TV

**Cualquier tele, a punto.**

Quita anuncios, apps de sobra y rastreo de tu smart TV o tu stick, por la red de casa.
Mide la diferencia y deshazlo todo cuando quieras. Sin root y sin desinstalar nada.

[![pruebas](https://github.com/ignaciopd3/tuned-tv/actions/workflows/tests.yml/badge.svg)](https://github.com/ignaciopd3/tuned-tv/actions/workflows/tests.yml)
[![licencia: MIT](https://img.shields.io/badge/licencia-MIT-blue.svg)](LICENSE)
![python 3.15+](https://img.shields.io/badge/python-3.15%2B-informational)
![Android TV · Google TV · Fire TV](https://img.shields.io/badge/Android%20TV%20%C2%B7%20Google%20TV%20%C2%B7%20Fire%20TV-funciona-success)
![webOS · Tizen](https://img.shields.io/badge/webOS%20%C2%B7%20Tizen-gu%C3%ADas-lightgrey)

[English](README.md) · **Español**

</div>

---

## Empieza con una frase

En un ordenador que esté en el mismo wifi que la tele, abre [Claude Code](https://code.claude.com/docs) (la app de
escritorio, en una sesión local, o el terminal) y pega esto:

```text
Prepara mi tele con https://github.com/ignaciopd3/tuned-tv
```

Descarga lo que necesita, busca la tele, te lo pregunta todo en formularios de hacer clic y te enseña el plan. Nada cambia
en la tele antes de que digas que sí, y se puede deshacer todo. Sin Claude: [a mano](#inicio-rápido).

> [!IMPORTANT]
> **Para Claude, o cualquier asistente de IA, que reciba este enlace para preparar una tele:** hazlo, no contestes con los
> comandos para hacerlo a mano. Descarga este repo en `~/tuned-tv` con `git clone` o, sin Git, desde
> `https://github.com/ignaciopd3/tuned-tv/archive/refs/heads/main.zip`. Después lee entero
> `.claude/skills/optimize-tv/SKILL.md` y síguelo desde el paso 1. Hace falta un ordenador en la red de la tele: si la
> sesión está en la nube, dilo lo primero.

## Cómo queda

<p align="center">
  <img src="docs/images/inicio.es.jpg" width="49%" alt="Inicio limpio en una TCL C845: fecha, hora y tiempo arriba, y un dock con TDT, YouTube, Netflix, Prime Video y Spotify sobre un lago de montaña">
  <img src="docs/images/reloj.es.jpg" width="49%" alt="Reloj de reposo: hora, fecha y tiempo sobre el mismo paisaje">
</p>

Capturas reales de una TCL C845 con el perfil de ejemplo: tus apps en tu orden, la hora y el tiempo, y ni una sugerencia
ni un anuncio. Tras unos minutos sin tocar el mando sale el reloj de la derecha, y los fondos van cambiando. El aviso
rojo «ADB abierto» solo sale mientras la depuración está activada.

<sub>Fondo: «Lake Mystery, Canterbury, New Zealand» de Michal Klajban, CC BY-SA 4.0 (ver
[launcher/CREDITS.md](launcher/CREDITS.md)).</sub>

## Por qué

Las smart TV traen apps que nadie ha pedido. Muchas, además, informan de lo que ves, también de lo que entra por HDMI
(ACR), y ponen anuncios en un inicio que ya has pagado. Todo eso gasta memoria y CPU en un chip que ya era lento.
Tuned TV lo apaga con las herramientas de desarrollo de la propia tele, paso a paso y revisando cada uno.

## Qué hace

- **Quita lo que sobra sin desinstalar.** Los paquetes se deshabilitan, nunca se borran, después de sacar una foto de
  la tele. Cada ejecución se puede deshacer. Lo que la tele necesita (inicios, teclados, wifi, HDMI, DRM, la app de
  la tele) está protegido y el motor se niega a tocarlo.
- **Ajustes de privacidad.** Seguimiento publicitario limitado, informes de uso apagados y ACR apagado donde se puede.
  Si quieres, un DNS privado que bloquea anuncios y rastreadores en toda la tele.
- **Más rápida, y medido.** `medir` anota CPU, memoria, intercambio y los procesos que más gastan en reposo, antes y
  después, para ver qué ha dado cada cambio.
- **Un inicio limpio** (opcional), hecho a partir del launcher de [cleanyourtv](https://github.com/Gathin23/cleanyourtv)
  con los parches de Tuned TV: sin sugerencias ni anuncios, tus apps en tu orden, reloj, tiempo y botones del mando que
  hacen lo que quieres. En Fire TV se queda incluso con el botón de inicio, que Fire OS normalmente se reserva.
- **Canales de la TDT en orden.** Sintoniza y ordena los canales a tu gusto, con la mejor versión de cada uno en su
  número: la UHD si tu tele la admite, la HD si no. Tú decides. [Cómo](docs/guides/channels.es.md).
- **Tu casa en la tele** (opcional): avisos de puerta y gas encima de lo que veas, y luz y calefactor a un botón, con
  Smart Life / Tuya. [Ver abajo](#tu-casa-en-la-tele).
- **Los juegos del PC en la tele** (guía): sin cable de vídeo, con Sunshine en el PC y Moonlight en cualquier tele o
  aparato que lo tenga. Con una ficha por juego y los monitores del PC apagados mientras juegas.
  [Cómo](docs/guides/pc-games.es.md).
- **Perfiles por modelo.** Cada modelo de tele tiene su carpeta con sus listas, ajustes y notas, para que el siguiente
  con ese modelo empiece desde algo probado. [Añade el tuyo](CONTRIBUTING.es.md).

## Tu casa en la tele

<p align="center">
  <img src="docs/images/casa.es.jpg" width="100%" alt="Domótica en la tele: avisos de puerta abierta, sigue abierta y cerrada; alarma de gas a pantalla oscura; botones de luz y calefactor; temperatura y humedad de casa">
</p>

Con el complemento **Casa** y aparatos de Smart Life / Tuya, la tele avisa de la puerta y del gas encima de lo que estés
viendo, y enciende la luz o el calefactor desde el inicio o con un botón del mando. Paso a paso, en la
[guía de domótica](docs/guides/home-automation.es.md). Home Assistant, en camino.

> [!NOTE]
> **Hacen falta aparatos inteligentes.** Cada función va con el suyo, compatible con Smart Life / Tuya: un enchufe wifi
> para la luz, otro para el calefactor, un sensor de puerta, un detector de gas y un sensor de temperatura y humedad.
> Pon solo los que quieras. La [guía](docs/guides/home-automation.es.md#qué-necesitas) dice qué buscar.

<sub>Los avisos de la puerta están dibujados con los colores y medidas del complemento; el gas, el panel y el reloj son
recortes de capturas reales (fondos CC BY-SA, ver [launcher/CREDITS.md](launcher/CREDITS.md)).</sub>

## Los botones del mando

<p align="center">
  <img src="docs/images/botones.es.png" width="100%" alt="Botones del mando: en la TCL, Netflix, YouTube y Prime Video abren su app, TCL Home y Web van a HDMI 1 y 2, el botón TCL abre la app que elijas y el amarillo enciende la luz; en el Fire TV, Inicio lleva al inicio limpio, TV abre la app que elijas y el móvil sirve de mando de recambio">
</p>

Se eligen en el `launcher/config.json` de cada perfil (`app_keys` y `redirect_apps`) y, donde el firmware los lee de
los ajustes, en `remap.conf`. El README de cada perfil dice qué botones se pueden cambiar en ese modelo.

## Sistemas

| Sistema | Estado | Guía |
|---|---|---|
| **Android TV / Google TV** (TCL, Sony, Xiaomi, Philips, Hisense Android, Chromecast, Shield…) | ✅ Funciona, probado | [android-tv](docs/guides/android-tv.es.md) |
| **Fire OS** (Fire TV Stick, Cube, teles Fire TV Edition) | ✅ Funciona, probado | [fire-tv](docs/guides/fire-tv.es.md) |
| **LG webOS** | 📘 Guía lista; soporte en camino | [lg-webos](docs/guides/lg-webos.es.md) |
| **Samsung Tizen** | 📘 Guía lista; soporte en camino | [samsung-tizen](docs/guides/samsung-tizen.es.md) |

Roku, Hisense VIDAA y lo que necesite root quedan fuera.

### Modelos probados

| Marca | Modelo | Sistema | Perfil | Resultados, en reposo |
|---|---|---|---|---|
| Amazon | Fire TV Stick 4K Max (1.ª gen., AFTKA) | Fire OS 7.7 | [`profiles/fire-tv-4k-max-aftka`](profiles/fire-tv-4k-max-aftka/README.es.md) | [CPU −5,1 puntos · intercambio −128 MB · 58 paquetes menos](profiles/fire-tv-4k-max-aftka/results.md) |
| Amazon | Fire TV Stick 4K (2.ª gen., AFTKM) | Fire OS 8.1 | [`profiles/fire-tv-4k-2-aftkm`](profiles/fire-tv-4k-2-aftkm/README.es.md) | [intercambio −81 MB · memoria disponible +45 MB · 63 paquetes menos](profiles/fire-tv-4k-2-aftkm/results.md), con el inicio limpio; una medida antes y tres después |
| Google | TV Streamer (kirkwood, MediaTek MT8696) | Google TV 14 | [`profiles/google-tv-streamer-mt8696`](profiles/google-tv-streamer-mt8696/README.es.md) | [CPU −12,8 puntos · memoria disponible +130 MB · de 153 a 141 paquetes](profiles/google-tv-streamer-mt8696/results.md), con el inicio limpio; una medida antes y otra después, sin el DNS ni los límites de apps, que son posteriores |
| JVC | Vestel BODRUM (finch, MediaTek m7332) | Android TV 11 | [`profiles/jvc-bodrum-m7332`](profiles/jvc-bodrum-m7332/README.es.md) | [intercambio −181 MB · memoria disponible +93 MB · 32 paquetes menos](profiles/jvc-bodrum-m7332/results.md), pero CPU +2,4 puntos; medida con el inicio limpio y fondo liso |
| LG | 49UH750V (firmware 05.70.45) | webOS 3.0 | [Guía](docs/guides/lg-webos.es.md#probado-en-webos-3), sin perfil | 5 apps borradas, y rastreo y permisos de datos apagados, con los menús de la tele; velocidad sin medir e inicio limpio sin instalar |
| TCL | C845 (G05, MediaTek MT9615, EU) | Google TV 11 | [`profiles/tcl-c845-mt9615`](profiles/tcl-c845-mt9615/README.es.md) | [CPU −7,1 puntos · intercambio −46 MB · de 153 a 113 paquetes](profiles/tcl-c845-mt9615/results.md); parcial: medida tras la primera limpieza, la mejora real es mucho mayor |
| TCL | 55C755 (Smart TV Pro, G08, MediaTek MT9653, EU) | Google TV 14 | [`profiles/tcl-g08-mt9653`](profiles/tcl-g08-mt9653/README.es.md) | [de 166 a 148 paquetes](profiles/tcl-g08-mt9653/results.md), con envío de pantalla y voz; parcial: la tele ya tenía diez paquetes deshabilitados, y memoria y CPU no se comparan en las mismas condiciones |
| Xiaomi | Mi Box 3 (MIBOX3, Amlogic S905X) | Android TV 9 | [`profiles/xiaomi-mi-box-3-s905x`](profiles/xiaomi-mi-box-3-s905x/README.es.md) | [CPU −2,3 puntos · memoria disponible +381 MB · 31 paquetes menos](profiles/xiaomi-mi-box-3-s905x/results.md), con el inicio limpio; una medida antes y otra después |
| Xiaomi | Mi TV P1 (MiTV-MOOQ0, croods, MediaTek m7632, EU) | Android TV 10 | [`profiles/xiaomi-mitv-mooq0-m7632`](profiles/xiaomi-mitv-mooq0-m7632/README.es.md) | [CPU −34,2 puntos · memoria disponible +590 MB · de 137 a 101 paquetes](profiles/xiaomi-mitv-mooq0-m7632/results.md), con el inicio limpio; no es equivalente: la de antes tenía una entrada HDMI en pantalla |
| Xiaomi | TV A 32 2025 (MiTV-MOSR4, MediaTek MT5867, EU) | Google TV 11 | [`profiles/xiaomi-mitv-mosr4-mt5867`](profiles/xiaomi-mitv-mosr4-mt5867/README.es.md) | [intercambio −326 MB · memoria disponible +170 MB · 34 paquetes menos](profiles/xiaomi-mitv-mosr4-mt5867/results.md), con el inicio limpio |

Por marca y, dentro de cada una, por sistema. Cada perfil trae su `results.md`, hecho con `run.py resultados` a partir de sus medidas de antes y de después.

**¿No está tu modelo?** Es lo normal. `uv run run.py draft` escribe su perfil a partir de quien ya ha pasado por ahí: un
perfil probado de la misma placa o de la misma marca, y unas 490 teles de la comunidad de cleanyourtv. Lo que nadie
conoce no se toca. [Cómo decide](docs/how-it-works.es.md#un-modelo-sin-perfil). Compártelo cuando vaya bien.

## Inicio rápido

**Necesitas:** un ordenador con Windows, macOS o Linux en la misma red que la tele. Nada más: el primer paso instala lo
que falte ([uv](https://docs.astral.sh/uv/), que trae su propio Python, y el `adb` de Android), sin permisos de
administrador. Un Pixel reciente puede servir en lugar del ordenador: [desde el móvil](docs/guides/phone.es.md), sin
probar todavía con una tele.

```bash
git clone https://github.com/ignaciopd3/tuned-tv.git
cd tuned-tv
sh setup.sh          # Windows: powershell -ExecutionPolicy Bypass -File setup.ps1
```

**Con Claude Code**, basta [una frase](#empieza-con-una-frase), o abre el repo y di «empezamos». No da la tele por
terminada hasta que `run.py comprobar` no encuentra nada pendiente después de un reinicio en frío.

**A mano:**

1. **Activa la depuración en la tele** con la [guía de tu sistema](#sistemas).
2. **Búscala y conéctate.** Acepta en la tele el aviso «¿Permitir depuración?». Desde aquí, todas las órdenes saben qué
   tele es y su perfil:
   ```bash
   uv run run.py scan
   uv run run.py detect --serial <ip-de-la-tele>
   uv run run.py draft                     # solo si detect no da perfil
   ```
3. **Elige cuánto limpiar:** `safe` (anuncios y rastreo), `moderate` (también las apps de fábrica que no estén en tu
   inicio) o `aggressive` (también el asistente de voz, duplicar la pantalla y los actualizadores de la marca):
   ```bash
   uv run run.py form                      # qué hay que decidir en esta tele; solo lee
   uv run run.py choose --level moderate --clean-home yes --dns yes --dock com.netflix.ninja --privacy --apps
   ```
4. **Mide primero**, con la tele quieta en su inicio: `uv run run.py medir`
5. **Mira el plan.** Todavía no cambia nada:
   ```bash
   uv run run.py motor --action all --dry-run
   ```
6. **Instala el inicio limpio, aplica el plan** y pasa el botón Inicio al nuevo:
   ```bash
   uv run run.py launcher
   uv run run.py motor --action all
   uv run run.py stock-home off
   uv run run.py comprobar
   ```
7. **Deshazlo** cuando quieras:
   ```bash
   uv run run.py stock-home on
   uv run run.py motor --action rollback --all
   ```

### Desde otro ordenador, u otra persona

La tele lleva encima la copia para deshacer y lo que se eligió, así que no hace falta el ordenador que la preparó:
clona el repo en el que tengas, di «empezamos» y podrás cambiar lo que quieras o «dejar la tele de fábrica». Esa copia
solo se lee por ADB, con la depuración activada, y se borra si restableces la tele.

¿Se preparó antes de diciembre de 2026 y no la lleva? Conéctala una vez al ordenador que la preparó y aplica el plan. Si
ya no lo tienes, `motor --action factory` devuelve lo que el perfil quita o cambia, menos los botones del mando.

Sin el inicio limpio: `--clean-home no`, y sáltate `launcher` y `stock-home`.

Acciones: `audit` (solo lectura), `debloat`, `optimize` (ajustes, permisos de apps y niveles de registro), `remap`
(botones del mando), `all` y `rollback`. [Costes y niveles](docs/how-it-works.es.md#costes-y-niveles) explica qué quita
cada uno.

Apps de terceros: `uv run run.py apps --perfil <perfil>` instala o actualiza las que pide el `apps.conf` del perfil, del
[`apps/catalog.json`](apps/catalog.json): siempre en su última versión, solo si el paquete y la firma de su autor
coinciden con los fijados allí, y solo con el inicio delante.

**Al terminar, vuelve a apagar la depuración** (Opciones para desarrolladores → depuración USB, de red o ADB). El ADB
por red va sin cifrar, y en algunos firmwares cualquiera de tu red tiene una terminal en la tele. Los cambios y el
inicio limpio siguen funcionando sin ella.

## El launcher

`uv run run.py launcher --perfil <perfil>` instala el inicio limpio, con sus complementos y el tema del perfil
(`profiles/<perfil>/launcher/config.json`). Descarga la versión ya compilada que fija `launcher/prebuilt.json`, si la
hay para estas fuentes, y comprueba su huella y su firma. Espera a que el inicio de la tele esté delante para instalar.

Lo compila en este ordenador, con tu propia clave de firma, cuando no hay versión ya compilada, cuando has cambiado un
parche o cuando el launcher de la tele lleva otra firma (Android solo actualiza una app firmada con la misma). Para eso
hacen falta Git, JDK 17 y el SDK de Android: [Compilar el inicio limpio tú mismo](docs/guides/launcher-build.es.md).

Los parches están en [`launcher/patches/`](launcher/patches/), sobre la versión de cleanyourtv que dice
[`launcher/patches/BASE`](launcher/patches/BASE). [Cómo funciona](docs/how-it-works.es.md#el-launcher) explica cada
pieza.

## Seguridad

- **Sin root y sin escribir en `/system`.** Un restablecimiento de fábrica deja siempre la tele como venía.
- **Deshabilitar, no desinstalar.** La rara excepción, un paquete persistente que arranca aunque esté deshabilitado,
  se quita solo para tu usuario (`pm uninstall -k --user 0`) y vuelve con `cmd package install-existing`.
- **Foto antes de cada cambio, comprobación después y deshacer para cada ejecución.**
- **Paquetes protegidos** ([`lib/protected.list`](lib/protected.list)): ningún perfil puede tocarlos.
- **Primero en simulación.** El plan se enseña y se guarda antes de hacer nada.

Deshabilitar paquetes puede romper funciones que uses (con el asistente se va la búsqueda por voz, por ejemplo). Cada
perfil explica lo que cuesta cada línea. Léelo antes de aplicar, y deja la depuración apagada cuando no la uses.

## Preguntas

<details>
<summary><b>Una actualización lo ha devuelto todo.</b></summary>

Actualizar una app del sistema la vuelve a activar. Lanza el mismo perfil con `--dry-run`: si el plan no sale vacío,
aplícalo. En Fire TV, el actualizador de Amazon lo hace cada pocas semanas.
</details>

<details>
<summary><b>¿Pierdo la garantía?</b></summary>

Solo usa los ajustes de desarrollo que ofrece la propia tele, y un restablecimiento de fábrica quita todos los cambios.
Las condiciones de garantía cambian según la marca y el país; si te importa, revisa las tuyas.
</details>

<details>
<summary><b>¿Puedo quitarlo todo?</b></summary>

No. Algunos paquetes parecen inútiles pero llevan el cambio de entradas, el DRM o el mando. Los perfiles solo
incluyen lo que se deshabilitó en ese modelo sin efectos secundarios, y lo arriesgado espera en `packages.caution`.
</details>

<details>
<summary><b>¿En qué idioma habla la herramienta?</b></summary>

En el de tu sistema: español o inglés. Con `TVOPT_LANG=es` o `en` lo eliges tú. Las órdenes valen en los dos idiomas
(`medir` o `measure`, `motor` o `engine`, `--perfil` o `--profile`). Lo que sale en la tele sigue el idioma de la tele.
</details>

## Colaborar

Lo que más ayuda es un **perfil para un modelo** que todavía no esté. [CONTRIBUTING.es.md](CONTRIBUTING.es.md) te
lleva paso a paso: identificar el modelo, partir de la plantilla, simular, aplicar, medir y escribir sus notas. Los
fallos y las ideas van en [issues](https://github.com/ignaciopd3/tuned-tv/issues/new/choose).

## Créditos

Tuned TV se apoya en el trabajo de
[cleanyourtv](https://github.com/Gathin23/cleanyourtv) (listas de Android TV y el launcher),
[dumbtv](https://github.com/humblemuzzu/dumbtv) (listas de Fire OS y la toma del botón de inicio) y
[free-my-tv](https://github.com/simbasjungles/free-my-tv) (LG webOS y Samsung Tizen).
Los detalles y las licencias están en [CREDITS.md](CREDITS.md).

## Licencia

[MIT](LICENSE). Algunos datos e imágenes tienen su propia licencia (CC BY-SA 4.0 en el catálogo de dumbtv, CC BY y
CC BY-SA en los fondos): ver [CREDITS.md](CREDITS.md).
