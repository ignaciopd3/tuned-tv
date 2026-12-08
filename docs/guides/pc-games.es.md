# Jugar a los juegos del PC en la tele

[English](pc-games.md) · [Volver al README](../../README.es.md)

**Sirve para** cualquier tele o aparato que tenga Moonlight: Android TV y Google TV, Fire TV, LG webOS, Samsung
Tizen, Apple TV, móviles y tabletas, otro ordenador, Steam Deck, Xbox… La [tabla](#2-la-tele-o-el-aparato-moonlight)
dice de dónde sale en cada uno.

**Estado:** ✅ probado en una TCL C845 (Android TV 11) con un PC con Windows 11 y una gráfica NVIDIA: 1440p a 60
fotogramas por segundo, los dos por Wi-Fi de 5 GHz. Para los demás aparatos, la guía recoge lo que publica cada
proyecto; aquí no se han probado.

## Cómo funciona

El juego se ejecuta en el PC. [Sunshine](https://github.com/LizardByte/Sunshine) captura la imagen y el sonido, los
comprime con la gráfica y los manda por la red de casa. [Moonlight](https://moonlight-stream.org), en la tele, los
enseña y devuelve al PC lo que haces con el mando. Sin cable de vídeo, sin cuentas y sin nube: nada sale de tu casa.

Los dos son software libre (GPLv3) y se instalan de sus sitios oficiales. Tuned TV no los incluye ni los modifica:
pone esta guía y cuatro herramientas pequeñas en [`tools/`](../../tools) para bajar lo que hay que instalar, las
fichas de los juegos, los monitores del PC y medir.

## Qué necesitas

- **Un PC con una gráfica NVIDIA, AMD o Intel** que comprima vídeo (casi todas las de los últimos diez años). Windows,
  Linux o macOS; las herramientas de `tools/` son para Windows.
- **Una red de casa decente.** Lo que más ayuda es enchufar el PC al router por cable. La tele, por Wi-Fi de 5 GHz o
  por cable; en muchas teles el puerto de red es de 100 Mbps y el Wi-Fi rinde más.
- **Un mando.** Unido al PC si está cerca, o a la tele.

**Todo lo que hay que instalar, de una vez.** Son dos programas: Sunshine en el PC y Moonlight en la tele. Esta orden
baja la última versión oficial de los dos, para cada tipo de aparato, a `.tv-opt\pc-games` en tu carpeta personal:

```powershell
uv run python tools/pc_games_setup.py all
```

Trae Sunshine para Windows y Moonlight para Android TV y Fire TV, LG, Samsung y otro PC con Windows. Cada archivo
sale del proyecto oficial en GitHub y se comprueba con la huella que GitHub publica; si no coincide, no se guarda. En
Apple, Xbox y los demás, Moonlight se instala desde su tienda. Los pasos 1 y 2 dicen cómo instalar cada uno.

## 1. El PC: Sunshine

1. Instálalo. En Windows:

   ```powershell
   winget install LizardByte.Sunshine
   ```

   O abre el instalador que bajó la orden de arriba. En Linux y macOS, de su
   [documentación](https://docs.lizardbyte.dev/projects/sunshine).
2. Abre `https://localhost:47990` en el navegador del PC (avisa del certificado: es el tuyo propio) y crea un usuario
   y una contraseña. Solo valen para esa página.

En Windows queda como servicio: arranca solo con el PC y no hay que abrir nada antes de jugar. Parado ocupa unos
100 MB de memoria y no usa el codificador de la gráfica.

## 2. La tele o el aparato: Moonlight

| Aparato | De dónde sale | Notas |
|---|---|---|
| **Android TV / Google TV** (TCL, Sony, Xiaomi, Philips, Chromecast, Shield…) | [Google Play](https://play.google.com/store/apps/details?id=com.limelight): «Moonlight Game Streaming» | Sin tienda, por ADB ([cómo conectar](android-tv.es.md)): `uv run python tools/pc_games_setup.py --install android` baja el [APK oficial](https://github.com/moonlight-stream/moonlight-android/releases) y lo instala cuando la tele está en el inicio |
| **Fire TV** (Stick, Cube, teles Fire TV) | [Amazon Appstore](https://www.amazon.com/gp/product/B00JK4MFN2) | La misma app que en Android |
| **LG webOS** | [Moonlight TV](https://github.com/mariotaku/moonlight-tv), de la comunidad | No está en la tienda de LG. Con el [modo desarrollador](lg-webos.es.md#2-activa-el-modo-desarrollador) y [webOS Dev Manager](https://github.com/webosbrew/dev-manager-desktop). El modo desarrollador caduca y hay que renovarlo |
| **Samsung Tizen** | [Moonlight Tizen](https://github.com/brightcraft/moonlight-tizen), de la comunidad | No está en la tienda de Samsung. Teles de 2020 en adelante (Tizen 5.5); para las de 2019 hay [otra versión](https://github.com/WMP/moonlight-tizen50). Sigue su [guía de instalación](https://github.com/brightcraft/moonlight-tizen/wiki/Installation-Guide); el modo desarrollador se activa [así](samsung-tizen.es.md#2-activa-el-modo-desarrollador). Su autor avisa de que deja de mantenerlo activamente |
| **Apple TV, iPhone, iPad** | [App Store](https://apps.apple.com/us/app/moonlight-game-streaming/id1000551566) | |
| **Móvil o tableta Android** | Google Play o [F-Droid](https://f-droid.org/packages/com.limelight) | |
| **Windows, macOS, Linux, Steam Deck, Raspberry Pi 4 y 5** | [Moonlight para PC](https://github.com/moonlight-stream/moonlight-qt/releases) | En Linux y Steam Deck, también en [Flathub](https://flathub.org/apps/details/com.moonlight_stream.Moonlight) |
| **Chromebook** | [Chrome Web Store](https://chrome.google.com/webstore/detail/moonlight-game-streaming/gemamigbbenahjlfnmlfdjhdnkpbkfjj) | |
| **Xbox One, Xbox Series** | [Microsoft Store](https://apps.microsoft.com/store/detail/moonlight-uwp/9MW1BS08ZBTH): «Moonlight UWP», de la comunidad | |
| **PS Vita, Nintendo Switch, Wii U** | Versiones caseras, enlazadas en [moonlight-stream.org](https://moonlight-stream.org) | Piden una consola modificada |

**Roku, Hisense VIDAA y las teles sin ninguna de estas:** no hay Moonlight para ellas. Lo más simple es un Fire TV
Stick o un Chromecast con Google TV en un HDMI, y seguir la fila de arriba.

## 3. Emparejar (una sola vez)

1. Abre Moonlight. El PC sale solo si están en la misma red; si no, añádelo por su IP.
2. Elige el PC: Moonlight enseña un PIN de cuatro cifras.
3. En el PC, `https://localhost:47990` → pestaña **PIN**: escribe el PIN y un nombre para el aparato.

> **Trampa con el mando de la tele** (Moonlight 12.2 para Android): la ventana del PIN nace con el foco en
> «Aceptar», y pulsar OK la cierra sin cancelar el emparejamiento. Sunshine guarda esa petición 5 minutos y rechaza
> cualquier otra del mismo aparato, así que cada reintento se cierra solo. Salida: cierra Moonlight, espera 5
> minutos, pulsa OK una sola vez sobre el PC y no toques nada más hasta escribir el PIN en el PC.

## 4. Ajustes que importan

En los ajustes de Moonlight:

- **Resolución y fotogramas.** De fábrica viene en 720p y se ve borroso. Sube a 1080p, 1440p o 4K, a 60.
- **Tasa de bits.** A más, mejor imagen y más exigencia a la red. Como referencia, 40 Mbps para 1440p a 60.
- **Códec.** HEVC (H.265) si el aparato lo admite; AV1 solo si la gráfica del PC lo comprime. HDR, si la tele y el
  PC lo tienen.

Lo que conviene saber:

- **El techo suele ser 60 fotogramas.** Muchas teles solo dan 60 Hz a sus apps, aunque el panel llegue a 120 o 144
  por HDMI.
- **Sunshine transmite la pantalla del PC.** Para ver 4K de verdad, esa pantalla tiene que ser 4K; si no, solo se
  amplía.
- **Limita el juego a 60.** Con la gráfica al 99 % el juego le quita sitio a la compresión. Medido: de 59,6 a unos 55
  fotogramas por segundo.

## 5. Una ficha por juego

Sin esto, Moonlight solo enseña «Desktop» y «Steam Big Picture». Con esto, una ficha con su carátula por cada juego:
se elige con el mando de la tele y arranca.

```powershell
uv run python tools/sunshine_apps.py
```

Busca los juegos de Steam y los de Epic, baja las carátulas y deja la lista en `.tv-opt\sunshine` dentro de tu
carpeta personal. No toca Sunshine. Para los juegos de otro origen, dale una lista (`--extra juegos.json`):

```json
[
  {"name": "Outer Wilds", "exe": "D:\\Juegos\\Outer Wilds\\OuterWilds.exe", "steam": 753640}
]
```

`steam` es opcional: es el número del juego en la tienda de Steam y solo sirve para la carátula.

Para instalarla, en una ventana de **PowerShell abierta como administrador**:

```powershell
$cfg = "$env:ProgramFiles\Sunshine\config"
if (-not (Test-Path "$cfg\apps.json.original")) { Copy-Item "$cfg\apps.json" "$cfg\apps.json.original" }
Copy-Item "$HOME\.tv-opt\sunshine\apps.json" "$cfg\apps.json" -Force
Restart-Service SunshineService
```

La lista de antes queda en `apps.json.original`. Si prefieres hacerlo a mano, se añaden una a una en
`https://localhost:47990` → **Applications**.

> **Trampa:** un juego marcado «Ejecutar como administrador» no arranca desde Sunshine (error 740 en su registro,
> y en la tele, «Error de conexión»). Su ficha necesita `"elevated": true`. La herramienta lo lee del registro de
> Windows y lo pone sola; a mano, es la opción de permisos elevados de la ficha.

## 6. El mando

- **Unido a la tele o al aparato:** lo más simple, sin instalar nada más. Moonlight se lo pasa al PC y Sunshine se lo
  presenta al juego como un mando de Xbox 360 o un DualShock 4, según el que sea.
- **Unido al PC** (Bluetooth o cable), si el PC está cerca de donde juegas: es lo que menos retraso tiene.
- Muchos juegos dejan de atender al mando si su ventana pierde el foco en el PC.

**Mandos de PlayStation (DualSense, DualShock 4) unidos al PC.** Windows no los presenta como un mando corriente y,
por Bluetooth, muchos juegos no los ven. Por orden de sencillez:

1. **Juegos de Steam: Steam Input.** Viene con Steam y es gratis: en Parámetros → Mando, activa Steam Input para
   mandos de PlayStation. Un juego de fuera también lo aprovecha si lo añades a Steam como «juego que no es de Steam».
2. **Juegos que no son de Steam: [DS4Windows](https://github.com/schmaldeo/DS4Windows).** Gratis. El PC ve un mando
   de Xbox o un DualShock 4 que todos los juegos entienden. Funciona, pero ya no se actualiza: la versión original
   (3.3.3) y su continuación (3.9.9) están archivadas.
3. **Gatillos adaptativos y vibración fina del DualSense:** [DSX](https://store.steampowered.com/app/1812620/DSX/),
   de pago. Solo si los echas de menos.
4. **Por cable USB,** muchos juegos recientes reconocen el DualSense sin nada más.

## 7. Apagar los monitores del PC mientras se juega en la tele

Para no tener los monitores encendidos sin nadie delante. [`tools/pc_monitors.py`](../../tools/pc_monitors.py) les
manda la orden de energía por su propio cable (DDC/CI). Windows sigue creyendo que están encendidos, así que la
transmisión no se corta y no cambia nada en la configuración de pantallas. Sin controladores ni permisos de
administrador.

```powershell
uv run python tools/pc_monitors.py status    # qué monitores contestan
uv run python tools/pc_monitors.py toggle    # apaga; otra vez, enciende
```

Si un monitor no contesta en `status`, mira si tiene **DDC/CI** apagado en su menú. Apagar dos monitores cuesta 1,4 s.

**Con una tecla.** Un acceso directo con atajo de teclado, desde la carpeta del repo:

```powershell
$repo = (Get-Location).Path
$lnk = (New-Object -ComObject WScript.Shell).CreateShortcut("$([Environment]::GetFolderPath('Desktop'))\Monitores.lnk")
$lnk.TargetPath = "$repo\.venv\Scripts\pythonw.exe"
$lnk.Arguments = "`"$repo\tools\pc_monitors.py`" toggle"
$lnk.Hotkey = "CTRL+ALT+F12"
$lnk.Save()
```

Si la tecla no hace nada, ya la tiene otro programa: elige otra.

**Con un botón del mando.** `pad` hace lo mismo que `toggle`, pero solo apaga si hay un aparato conectado a Sunshine.
Así el botón no apaga nada cuando juegas sentado delante del PC. Encender, enciende siempre. En DS4Windows: edita el
perfil → **Special Actions** → nueva acción **Launch Program**, con el botón que quieras (en el DualSense, el de
silencio va bien), el programa `…\.venv\Scripts\pythonw.exe` y los argumentos `"…\tools\pc_monitors.py" pad`. Luego
marca la acción en el perfil.

Lo que conviene saber:

- Al encenderlos con un juego en marcha, algún monitor se reconecta y la tele pierde unos segundos de imagen; el
  juego puede quedar detrás de otra ventana. Mejor apagar y encender antes de empezar o al terminar.
- El disparo desde el botón del mando está montado pero sin probar con el mando en la mano; la orden `pad` sí.

## 8. Medir

Con un juego en marcha en una tele Android (Android TV, Google TV o Fire TV) y la
[depuración activada](android-tv.es.md):

```bash
export TV_SERIAL=<ip-de-la-tele>:5555
uv run python tools/stream_fps.py 60
```

Cuenta los fotogramas que la tele presenta de verdad, cuántos llegan tarde y, con una gráfica NVIDIA, lo que
trabajan la gráfica y su codificador. Solo lee. Si la media baja de 60 con la gráfica al tope, limita el juego a 60;
si baja con la gráfica holgada, baja la tasa de bits o mejora la red.

En la TCL C845, 10 minutos de un juego exigente a 1440p y 60: 93 % de los fotogramas a tiempo, 6,9 % repetidos una
vez y 0,1 % con un hueco mayor.

## El día a día

1. Enciende el PC. Sunshine arranca solo.
2. Abre Moonlight en la tele y elige el juego.
3. Para dejarlo: en Android, **Atrás** en el mando de la tele corta la imagen, pero el juego sigue abierto en el
   PC. Para cerrarlo desde la tele, pulsa OK sobre su ficha → **Cerrar sesión**.

## Límites

- **Un PC es un solo escritorio.** Quien juega en la tele ocupa el PC: el juego necesita la pantalla principal y el
  foco. Dos personas a la vez, una en el PC y otra en la tele, piden otro equipo.
- **El PC tiene que estar encendido** y sin suspenderse.
- **Fuera de casa** también se puede, pero pide abrir puertos en el router o una VPN. Esta guía no lo cubre.

## Deshacer

- Fichas: copia `apps.json.original` sobre `apps.json` en la carpeta de Sunshine y reinicia el servicio.
- PC: `winget uninstall LizardByte.Sunshine`. Tele: desinstala Moonlight como cualquier app.
- Monitores: borra el acceso directo y la acción de DS4Windows.
- Instaladores bajados: borra la carpeta `.tv-opt\pc-games`.

## Créditos

[Sunshine](https://github.com/LizardByte/Sunshine) (LizardByte) y [Moonlight](https://moonlight-stream.org), con
sus versiones de la comunidad para [webOS](https://github.com/mariotaku/moonlight-tv),
[Tizen](https://github.com/brightcraft/moonlight-tizen) y
[Xbox](https://github.com/TheElixZammuto/moonlight-xbox). Tuned TV no copia código de ninguno.
