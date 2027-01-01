# Cómo funciona Tuned TV

[English](how-it-works.md) · [Volver al README](../README.es.md)

```
profiles/<tele>/  ──►  motor (run.py motor)  ──►  la tele, por ADB
                         foto → auditoría → plan → aplicar en un lote → comprobar
                         └─► ~/.tv-opt/devices/<perfil>-<id>/backups/<run>/  (fotos, plan, rollback.sh; nunca van a git)
launcher/         ──►  run.py launcher: cleanyourtv + parches → compilar (con caché) → instalar → tema
run.py medir      ──►  ~/.tv-opt/devices/<perfil>-<id>/backups/medidas/<hora>.json y .md, comparado con la anterior
```

## Perfiles

Una carpeta por modelo de tele, en `profiles/`. Cada línea de las listas lleva su motivo detrás de `#`, y si falta un
archivo es que no hay nada de ese tipo.

| Archivo | Qué lleva | Formato |
|---|---|---|
| `profile.env` | Nombre y la propiedad que identifica el modelo; el motor rechaza cualquier tele que no coincida | `PROFILE_NAME=…`, `MATCH_PROP=ro.…`, `MATCH_VALUE=…` |
| `packages.remove` | Paquetes que se deshabilitan | `paquete [disable\|uninstall] [coste]   # motivo` |
| `packages.caution` | Paquetes opcionales, solo con `--include-caution`; `# KEEP paquete` documenta lo que se queda a propósito | igual |
| `settings.conf` | Ajustes de Android | `system\|secure\|global  clave  valor   # motivo` |
| `appops.conf` | Permisos de apps, como el trabajo en segundo plano | `paquete OPERACIÓN modo   # motivo` (`allow`, `ignore`, `deny`, `default`, `foreground`) |
| `props.conf` | Niveles de registro (solo `log.tag.*` y `persist.log.tag.*`; sin root no se puede más) | `propiedad nivel   # motivo` |
| `remap.conf` | Botones del mando, donde el firmware los lee de los ajustes | igual que `settings.conf` |
| `launcher/config.json` | Tema y comportamiento del inicio limpio | claves de tema de cleanyourtv más las de Tuned TV |
| `README.md` | Qué hace el perfil en ese modelo, por qué, sus rarezas y sus medidas | Markdown (y `README.es.md`) |

`lib/protected.list` es la lista de paquetes que ningún perfil puede tocar: inicios, teclados, wifi, HDMI, DRM, la app
de la tele y Prime Video en Fire OS. El motor protege además el teclado activo de cada tele.

### Un modelo sin perfil

`uv run run.py draft` escribe su perfil, sin cambiar nada en la tele. Lee el modelo y sus paquetes y busca quién ha
pasado antes por ahí. De cada paquete decide el primero que lo nombra:

1. un perfil de aquí con la misma placa (`G08`, `MiTV-MOSR4`…);
2. uno de la misma marca;
3. los demás perfiles, por mayoría;
4. la comunidad: [`lib/community.json`](../lib/community.json) resume las listas de unas 490 teles probadas para
   cleanyourtv, primero las de la misma placa, luego las de la marca y luego todas.

Un `# KEEP` de un perfil de la placa o de la marca gana a cualquier lista. A la comunidad se le pide un motivo escrito y
bastantes más teles que quitaran el paquete que teles que lo dejaran. Lo que no tiene pruebas bastantes se queda como
está, apuntado al final de `packages.caution`; el núcleo de Android, los teclados, las entradas, el DRM y la TV en
directo no entran nunca en un borrador, ni tampoco las apps que instaló la casa. Los ajustes, los permisos y el inicio
limpio salen del perfil más cercano, sin las entradas de otra placa. Los botones de apps del mando, que en algunas teles
dejan de ir sin el inicio de serie, salen de dueños de la misma placa o de tres de la misma marca que coincidan.

`tests/test_draft.py` esconde cada perfil probado, uno a uno, y comprueba que el borrador sigue encontrando al menos el
80 % de lo que quita.

### Costes y niveles

Un paquete que alguien puede echar de menos lleva su coste: `apps` (una app de fábrica), `home` (solo sirve al inicio
de serie), `voice` (voz), `cast` (duplicar pantalla), `updates` (actualizadores), `remote` (emparejar mandos Bluetooth)
o `access` (lector de pantalla). `--level`, o lo que guardó `run.py choose` para esa tele, decide qué se quita:

| Nivel | Deshabilita |
|---|---|
| `safe` | `packages.remove`, menos lo que tiene un coste |
| `moderate` | también lo que no tiene coste en `packages.caution` y las `apps` de fábrica que no están en el inicio |
| `aggressive` | todo, como `--include-caution` |

Lo marcado `home` se quita en cualquier nivel si se eligió el inicio limpio, y se queda si se rechazó. Sin nivel,
`packages.remove` va entero y `packages.caution` solo con `--include-caution`, como siempre.

### Lo que quiere cada casa

Nada se aplica a una tele hasta que alguien ha dicho qué quiere en ella. Las preguntas las hace quien la prepara, en su
ordenador o en su móvil; en la pantalla de la tele no sale nada.

1. `run.py form` lee cómo está la tele y dice qué hay que decidir: cuántos paquetes quitaría cada nivel, qué dejaría de
   funcionar de lo que tiene esa tele, su DNS, sus apps, qué interruptores de privacidad siguen encendidos y qué hay en
   los HDMI. Lo que ya está hecho, o esa tele no tiene, no se pregunta.
2. `run.py choose` guarda las respuestas en `~/.tv-opt/devices/<perfil>-<id>/answers.json`. La primera vez se niega si
   falta alguna; después, lo que no se nombra no cambia.
3. El motor y el inicio limpio se niegan a tocar una tele sin respuestas. A mano, `--level` cuenta como una.

El perfil no se edita nunca para una casa: lo que alguien eligió para la suya no llega a otra tele.

## El motor

`uv run run.py motor --profile <tele> --action <acción> [--dry-run] [--include-caution]`

1. **Conecta y comprueba** que la tele es el modelo del perfil (`MATCH_PROP` = `MATCH_VALUE`). Si no, no hace nada
   (salida 3).
2. **Foto:** paquetes (todos, de sistema, de terceros y deshabilitados), los ajustes de los tres espacios, los permisos
   de apps y las propiedades de registro, en una sola ida y vuelta.
3. **Auditoría y plan:** compara el perfil con la foto. Al plan solo van las diferencias, así que lanzar un perfil dos
   veces no cambia nada la segunda. Los paquetes que no existen en esa tele se saltan con un aviso.
   El asistente de primer arranque (`setupwraith`) se queda mientras el wifi guardado sea suyo: al deshabilitar una app,
   Android borra sus redes, y la tele se quedaría sin conexión a medias. El motor lo avisa, y se va cuando se olvida el
   wifi y se vuelve a conectar en los ajustes de la tele, o si va por cable.
4. **Aplicar** (sin `--dry-run`): `rollback.sh` se escribe *antes* de cambiar nada, y después el plan entero va en un
   solo lote a la tele.
5. **Comprobar:** una segunda foto (`after/`) verifica cada cambio. Salida 4 si algo no se aplicó.

Cada ejecución deja una carpeta en `~/.tv-opt/devices/<perfil>-<id>/backups/<fecha-hora>/`: `before/`, `after/`, `plan.txt`,
`apply.out`, `rollback.sh` y `run.log`. Las copias llevan datos del aparato (el identificador de Android, por ejemplo),
así que git las ignora.

La tele lleva la misma carpeta en un solo archivo (`/data/local/tmp/tuned-tv.tgz`), que se escribe antes de cada cambio
y solo se lee por ADB. Al conectar un ordenador, las ejecuciones se suman y vale lo último que se eligió: así cualquiera
puede cambiar o deshacer lo que hizo otro.

| Acción | Hace |
|---|---|
| `audit` | Solo lectura: qué tiene la tele y qué cambiaría el perfil |
| `debloat` | `packages.remove` (y `packages.caution` con `--include-caution`) |
| `optimize` | `settings.conf`, `appops.conf` y `props.conf` |
| `remap` | `remap.conf` |
| `all` | Todo lo anterior |
| `rollback` | Deshace la última ejecución, una concreta (`--from <run>`) o todas las pendientes (`--all`), de la más reciente a la más antigua. Con `--dry-run` solo enseña lo que desharía |
| `factory` | Sin copias que deshacer: devuelve lo que el perfil quita o cambia, menos `remap.conf` |

## Medir

`uv run run.py medir --perfil <tele>` no cambia nada. Anota, en un solo lote:

- la CPU ocupada durante un rato, y los procesos que más gastan;
- la memoria disponible y el intercambio;
- los procesos que más memoria usan;
- el número de paquetes activos;
- cuántos de 20 servidores conocidos de rastreo y anuncios sigue encontrando la tele (un ping a cada uno), que es lo que
  corta un DNS que bloquea anuncios.

El informe se guarda en JSON y en Markdown y se compara con la medida anterior. Mide con la tele quieta en su inicio:
con un vídeo puesto las cifras no se pueden comparar.

## El launcher

`uv run run.py launcher --perfil <tele> [--solo-compilar] [--forzar]`

1. **Versión ya compilada:** `launcher/prebuilt.json` fija la Release de unas fuentes: su huella, el certificado que
   la firma y el sha256 de cada APK. Se usa si esas fuentes son las de aquí y nada nuestro en la tele lleva otra
   firma. Si no, los pasos 2 y 3.
2. **Código:** cleanyourtv en el commit de `launcher/patches/BASE`, más `launcher/patches/*.patch` en orden, más los
   complementos de `launcher/patches/ADDONS`. Se preparan en el clon de cleanyourtv, en una rama
   `tv-opt-<perfil>`. Lo que solo quiere una casa, como una ficha con su propia imagen, va en parches en
   `~/.tv-opt/devices/<perfil>-<id>/launcher/patches/`, que se aplican al final; con ellos, el launcher siempre se
   compila aquí.
3. **Compilar** con Gradle, con las pruebas unitarias del launcher. Los APK se guardan en `~/.tv-opt/cache` con una
   huella de los parches, los complementos y la clave de firma, así que un launcher sin cambios no se vuelve a
   compilar.
4. **Instalar solo lo que cambia** (comparando la huella con lo que tiene la tele), primero los complementos y al final
   el launcher. Espera a que el inicio de la tele esté delante, porque instalar reinicia el inicio y no debe cortar lo
   que se está viendo.
5. **Tema:** `config.json`, los fondos y sus créditos se envían por el proveedor de contenido del launcher, solo si
   cambiaron. Lo que el motor quita de esa tele también se oculta, así que una app que el firmware reactive no tiene
   ficha. Después se reinicia el inicio y se vuelven a conectar sus ayudantes del mando.
6. **Extras de Fire OS:** Fire OS reserva el inicio a su launcher, así que el perfil pone `stock_home_redirect` y el
   servicio de accesibilidad del launcher devuelve a su sitio el inicio de Amazon. Con `restore_key_services`,
   `run.py launcher` da además los permisos que reponen la accesibilidad tras un cierre forzado (GuardRevival).

Cada parche es un commit con un mensaje que explica qué hace y por qué; leer
[`launcher/patches/`](../launcher/patches/) en orden cuenta la historia del launcher.

## Pruebas

- **Pruebas unitarias:** cubren la lectura de archivos, los planes, las medidas, las piezas del launcher y el detector
  de datos privados, y no necesitan tele.
- **Escenarios del motor** (`tests/test_engine_scenarios.py`): acciones completas contra una tele simulada
  (`tests/fake_adb.sh`, `tests/fake_device.sh`), con aplicar, deshacer, paquetes protegidos y errores de conexión.
- **CI:** ruff, ruff format, pyright, pytest y `python -m tvopt.core.privacy` en cada push y cada pull request.
