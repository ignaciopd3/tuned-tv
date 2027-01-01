# Desde un móvil Android, sin ordenador

[English](phone.md) · [Volver al README](../../README.es.md)

> [!WARNING]
> **Sin probar todavía con una tele.** Cada pieza funciona por su cuenta (el Linux del móvil, Claude Code dentro y ADB
> por wifi), pero nadie ha preparado una tele entera así con Tuned TV. La primera vez, ten un ordenador a mano.

Los Pixel recientes llevan un Linux de verdad dentro (el *entorno de desarrollo de Linux* de Android), visto en marcha
con Claude Code en un Pixel 6 y un Pixel 10 Pro. Tu cuenta y tus sesiones se quedan en tu móvil: no se instala nada en
el ordenador de nadie. El móvil tiene que estar en el **mismo wifi que la tele**.

## Una sola vez, en casa

1. Ajustes → Información del teléfono → pulsa **Número de compilación** 7 veces.
2. Ajustes → Sistema → Opciones para desarrolladores → **Entorno de desarrollo de Linux** → activado. Si no sale, este
   móvil no puede.
3. Abre la app **Terminal** y deja que se descargue (varios cientos de megas: con wifi).
4. En sus ajustes (el engranaje) → Opciones avanzadas, sube la **memoria** a 4 GB si te deja.
5. Escribe esto, línea a línea. Si pegas varias a la vez, se rompen:
   ```bash
   sudo apt update
   sudo apt install -y git adb
   curl -fsSL https://claude.ai/install.sh | bash
   export PATH="$HOME/.local/bin:$PATH"
   claude
   ```
6. Inicia sesión. Si el navegador da un error de red, baja las notificaciones y acepta el **puerto** por el que pregunta
   Android.

El `adb` es el de Debian a propósito: Google solo publica el suyo para procesadores de PC.

## Con cada tele

1. Ajustes de Terminal → Opciones avanzadas → **Mantener activo**: 2 horas. Si no, Android puede pararlo con la pantalla
   apagada.
2. Activa la depuración en la tele: [Android TV y Google TV](android-tv.es.md), [Fire TV](fire-tv.es.md).
3. Mira la **dirección IP de la tele** en sus ajustes de red. El Linux del móvil tiene una red propia, así que la búsqueda
   automática no ve la tele.
4. Abre `claude` y di, con tu dirección:
   ```
   Prepara mi tele con https://github.com/ignaciopd3/tuned-tv. Está en 192.0.2.10
   ```

Para escribir desde la app de Claude en vez de la terminal, lanza `claude remote-control` en la carpeta `tuned-tv` y abre
esa sesión en la app.

## Si algo falla

| Qué pasa | Por qué |
|---|---|
| La tele no contesta | El móvil va por datos, por una VPN o por un wifi de invitados |
| Falta `adb` | `sudo apt install -y adb` |
| `launcher` dice que tiene que compilar | El inicio limpio no tiene versión lista para descargar, y las herramientas de Android no funcionan en un móvil: haz ese paso desde un ordenador o deja el inicio de serie |
| `apt` parece colgado | Se está actualizando solo por detrás: espera un minuto |
| Se ha parado todo a medias | Android ha cerrado la Terminal. Ábrela, `claude --continue` y di «sigue»: la tele lleva sus copias y no se pierde nada |
