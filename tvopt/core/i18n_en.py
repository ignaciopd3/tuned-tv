"""Los mensajes de tv-opt en inglés, por su texto en español (ver tvopt/core/i18n.py).

tests/test_i18n.py comprueba que estén todos los del código, que no sobre ninguno y que tengan los mismos huecos.
"""

from __future__ import annotations

EN: dict[str, str] = {
    # ---- setup, scan y detect
    "El índice de Google no trae platform-tools para este sistema": (
        "Google's index has no platform-tools for this system"
    ),
    "La descarga está dañada: {e}": "The download is corrupt: {e}",
    "adb: ya está ({path})": "adb: already here ({path})",
    "Descargo adb {version} de Google (licencia: {url})": "Downloading adb {version} from Google (licence: {url})",
    "La suma de {url} no coincide: no se instala": "The checksum of {url} does not match: not installing",
    "adb: instalado en {path}": "adb: installed in {path}",
    "prepara este ordenador: instala solo lo que falta para esa tele": (
        "prepares this computer: installs only what that TV needs and is missing"
    ),
    "el sistema de la tele": "the TV's system",
    "busca teles en la red de casa, sin tocar nada": "looks for TVs on the home network, without touching anything",
    "salida corta en JSON": "short JSON output",
    "Este ordenador no está en una red de casa: conéctalo a la misma red que la tele": (
        "This computer is not on a home network: connect it to the same network as the TV"
    ),
    "lista para conectar": "ready to connect",
    "falta activar la depuración": "debugging still has to be turned on",
    "No he encontrado ninguna tele: enciéndela y comprueba que está en esta red": (
        "No TV found: turn it on and check it is on this network"
    ),
    "conecta con la tele y dice qué modelo es y qué perfil le toca": (
        "connects to the TV and says which model it is and which profile fits"
    ),
    # ---- respuestas de la casa (choose)
    "answers.json: valor inválido en {field}": "answers.json: invalid value in {field}",
    "guarda lo elegido para la tele actual (lo que no se nombra, no cambia)": (
        "saves what was chosen for the current TV (what is not named does not change)"
    ),
    "qué hay que decidir en esta tele, según cómo está; solo lee": (
        "what has to be decided on this TV, depending on its state; read only"
    ),
    "Guarda lo elegido con run.py choose y esas opciones": "Save the choices with run.py choose and those options",
    "lo que se quiere apagado (sin nada detrás, nada): {names}": "what is wanted off (empty: nothing): {names}",
    "Antes, run.py form: dice qué hay que preguntar en esta tele, según cómo está": (
        "First, run.py form: it says what to ask about this TV, depending on its state"
    ),
    "Sin contestar: {options}. Pregúntalo y repite la orden con todo": (
        "Not answered: {options}. Ask, and run the command again with everything"
    ),
    "Nadie ha dicho qué quiere en esta tele: pregúntalo (run.py form) y guárdalo (choose)": (
        "Nobody has said what they want on this TV: ask (run.py form) and save it (choose)"
    ),
    "cuánto se limpia": "how much is cleaned",
    "cambiar el inicio de serie por el limpio": "replace the stock home with the clean one",
    "yes (el del perfil), no (ninguno) o un servidor DNS privado": (
        "yes (the profile's), no (none) or a private DNS server"
    ),
    "lo que se queda: paquetes o {costs}": "what stays: packages or {costs}",
    "apps del catálogo que se instalan": "catalog apps to install",
    "apps del inicio, en orden": "apps on the home screen, in order",
    "apps que van solo a la biblioteca": "apps that only go to the library",
    "No hay tele actual con perfil: ejecuta run.py detect": "There is no current TV with a profile: run run.py detect",
    "Nivel desconocido: {level}": "Unknown level: {level}",
    "En esta tele se eligió conservar el inicio de serie (run.py choose --clean-home yes)": (
        "This TV was set to keep its stock home (run.py choose --clean-home yes)"
    ),
    # ---- inicio de serie y adb
    "El inicio limpio no está instalado: antes, run.py launcher": (
        "The clean home is not installed: run run.py launcher first"
    ),
    "El inicio ya es el limpio": "Home is already the clean one",
    "No se pudo saber cuál es el inicio de serie: no se toca": (
        "Could not tell which the stock home is: leaving it alone"
    ),
    "Home pasó a {home} y no al inicio limpio: se ha vuelto al de serie": (
        "Home went to {home} instead of the clean home: back to the stock one"
    ),
    "Inicio de serie ({pkg}) deshabilitado: Home abre el limpio": (
        "Stock home ({pkg}) disabled: Home opens the clean one"
    ),
    "No consta qué inicio de serie se deshabilitó: el README del perfil dice cómo volver": (
        "There is no record of which stock home was disabled: the profile's README says how to go back"
    ),
    "Home sigue en {home}: elige el inicio de serie en los ajustes de la tele": (
        "Home is still {home}: pick the stock home in the TV's settings"
    ),
    "Home vuelve a ser el inicio de serie ({pkg})": "Home is the stock one again ({pkg})",
    "off: Home pasa al inicio limpio; on: vuelve al de serie": (
        "off: Home goes to the clean home; on: back to the stock one"
    ),
    "adb sobre la tele actual (adb shell …)": "adb on the current TV (adb shell …)",
    # ---- carpeta de cada aparato
    "{path} tiene copias de otra tele del mismo modelo: no se usan con esta": (
        "{path} holds backups of another TV of the same model: not used with this one"
    ),
    "{path} mezcla teles del mismo modelo: se copian solo las ejecuciones de esta": (
        "{path} mixes TVs of the same model: only this one's runs are copied"
    ),
    "Quedó una copia a medias en {path}: revísala y bórrala antes de seguir": (
        "A partial copy was left in {path}: check it and delete it before going on"
    ),
    "Copias de esta tele llevadas a {path} (las antiguas siguen en su sitio)": (
        "This TV's backups copied to {path} (the old ones stay where they were)"
    ),
    "Hay varias teles de este modelo: elige una con --device ({ids})": (
        "There are several TVs of this model: pick one with --device ({ids})"
    ),
    "No conozco la tele {device} de este perfil": "I do not know TV {device} of this profile",
    "cuál, si hay varias teles del mismo modelo": "which one, if there are several TVs of the same model",
    # ---- APK
    "APK no válido o dañado": "Invalid or corrupt APK",
    "APK sin firma v2: en Android 7 a 12 y Fire OS podría instalarse con otra firma": (
        "APK without a v2 signature: on Android 7 to 12 and Fire OS it could install under another signature"
    ),
    # ---- catálogo de apps
    "Catálogo de apps, «{app}»: {why}": 'App catalog, "{app}": {why}',
    "falta o es inválido el campo {field}": "missing or invalid field {field}",
    "source.asset no es una expresión regular válida": "source.asset is not a valid regular expression",
    "source.asset debe tener exactamente un grupo de captura": "source.asset must have exactly one capture group",
    "source.url debe ser https y estar en source.host": "source.url must be https and on source.host",
    "source.repo debe ser propietario/nombre": "source.repo must be owner/name",
    "No se pudo leer {path}: {e}": "Could not read {path}: {e}",
    # ---- descarga y verificación de apps
    "Redirección a otro dominio ({host}); se rechaza": "Redirect to another domain ({host}); refused",
    "No se pudo descargar {url}: {e}": "Could not download {url}: {e}",
    "Respuesta no válida de {url}": "Invalid response from {url}",
    "La descarga supera {mb} MB": "The download exceeds {mb} MB",
    "{app}: la descarga supera {mb} MB": "{app}: the download exceeds {mb} MB",
    "{app}: no hay ningún archivo que encaje en la versión «{tag}»": '{app}: no file matches release "{tag}"',
    "{app}: nombre de archivo no válido: {name}": "{app}: invalid file name: {name}",
    "{app}: la descarga no está en el repositorio {repo}": "{app}: the download is not in repository {repo}",
    "{app}: la versión no publica huella sha256; no se instala": (
        "{app}: the release publishes no sha256 digest; not installing"
    ),
    "{app}: no es un APK válido y firmado ({e})": "{app}: not a valid signed APK ({e})",
    "{app}: el paquete es «{got}», no «{want}»": '{app}: the package is "{got}", not "{want}"',
    "{app}: firma no fijada en el catálogo ({cert})": "{app}: signer not pinned in the catalog ({cert})",
    "{app}: la huella sha256 de la descarga no coincide con la publicada": (
        "{app}: the download's sha256 does not match the published one"
    ),
    "tipo de origen desconocido: {kind}": "unknown source type: {kind}",
    "No se pudo leer el catálogo de apps {path}: {e}": "Could not read the app catalog {path}: {e}",
    "El catálogo de apps {path} no es un objeto JSON": "The app catalog {path} is not a JSON object",
    "no es un objeto": "is not an object",
    "cert_sha256 debe tener 64 caracteres hexadecimales en minúsculas": (
        "cert_sha256 must be 64 lowercase hex characters"
    ),
    "{path}:{n}: app desconocida: {app}": "{path}:{n}: unknown app: {app}",
    # ---- ADB
    "Nombre de sección inválido: {name}": "Invalid section name: {name}",
    "Serial inválido: {serial}": "Invalid serial: {serial}",
    "La tele no respondió: {detail}": "The TV did not answer: {detail}",
    "La tele {serial} no respondió en {seconds:.0f} s": "The TV {serial} did not answer within {seconds:.0f} s",
    "No encuentro adb ({path}): ejecuta run.py setup": "adb not found ({path}): run run.py setup",
    "Acepta en la tele el aviso «¿Permitir la depuración USB?» (marca «Permitir siempre»)": (
        'Accept the "Allow USB debugging?" prompt on the TV (tick "Always allow")'
    ),
    "No se pudo conectar a {serial} en {seconds} s (estado: {state})": (
        "Could not connect to {serial} in {seconds} s (state: {state})"
    ),
    "Conectando con {serial} (hasta {seconds} s)…": "Connecting to {serial} (up to {seconds} s)…",
    "sin respuesta": "no answer",
    # ---- auditoría
    """# Auditoría · {profile} · run {run}

| Campo | Valor |
|---|---|
| Marca / modelo | {brand} / {model} |
| {match_prop} | {match_value} |
| Chip | {chip} (plataforma {platform}) |
| Producto / dispositivo | {product} / {device} |
| Android / SDK / parche | {android} |
| Build | {fingerprint} |
| ABI | {abi} |
| País (props) | {country} |
| Country code Wi-Fi (cmd wifi) | {cc} |

## Paquetes

| Instalados | Deshabilitados | Desinstalados (usuario 0) | Sistema | Terceros |
|---|---|---|---|---|
| {installed} | {disabled} | {uninstalled} | {system} | {third} |

Ficheros: `before/` (estado completo, solo lectura) · `audit/wifi.txt` · `audit/packages.paths` (APK de cada paquete)
""": """# Audit · {profile} · run {run}

| Field | Value |
|---|---|
| Brand / model | {brand} / {model} |
| {match_prop} | {match_value} |
| Chip | {chip} (platform {platform}) |
| Product / device | {product} / {device} |
| Android / SDK / patch | {android} |
| Build | {fingerprint} |
| ABI | {abi} |
| Country (props) | {country} |
| Wi-Fi country code (cmd wifi) | {cc} |

## Packages

| Installed | Disabled | Uninstalled (user 0) | System | Third-party |
|---|---|---|---|---|
| {installed} | {disabled} | {uninstalled} | {system} | {third} |

Files: `before/` (full state, read only) · `audit/wifi.txt` · `audit/packages.paths` (each package's APK)
""",
    "Auditoría: {path}": "Audit: {path}",
    "Diagnóstico Wi-Fi incompleto (audit/wifi.txt)": "Incomplete Wi-Fi diagnosis (audit/wifi.txt)",
    "No se pudieron leer las rutas de APK": "Could not read the APK paths",
    # ---- motor
    "Uso: run.py motor --profile <nombre> --action <audit|debloat|optimize|remap|all|rollback|factory> [opciones]\n"
    "  --serial <ip:puerto>  TV destino (por defecto, variable TV_SERIAL)\n"
    "  --dry-run             calcula y guarda el plan sin tocar la TV\n"
    "  --include-caution     incluye packages.caution en debloat/all\n"
    "  --level <nivel>       safe, moderate o aggressive (por defecto, lo elegido con run.py choose)\n"
    "  --json                una línea con el resumen; el detalle queda en la carpeta del run\n"
    "  --from <run>          rollback de un run concreto (nombre de su carpeta en backups/)\n"
    "  --all                 rollback de todos los runs pendientes, del más reciente al más antiguo\n"
    "  factory: sin copias que deshacer, devuelve lo que el perfil quita o cambia (los botones del mando, no)\n"
    "Salida: 0 ok · 1 error · 2 uso/perfil inválido · 3 TV distinta al perfil · 4 verificación fallida": (
        "Usage: run.py engine --profile <name> --action <audit|debloat|optimize|remap|all|rollback|factory> [options]\n"
        "  --serial <ip:port>    target TV (default: the TV_SERIAL variable)\n"
        "  --dry-run             works out and saves the plan without touching the TV\n"
        "  --include-caution     includes packages.caution in debloat/all\n"
        "  --level <level>       safe, moderate or aggressive (default: what run.py choose saved)\n"
        "  --json                one line with the summary; the detail stays in the run's folder\n"
        "  --from <run>          rolls back one run (its folder name in backups/)\n"
        "  --all                 rolls back every pending run, newest first\n"
        "  factory: with no backups to undo, brings back what the profile removes or changes (not the remote buttons)\n"
        "Exit: 0 ok · 1 error · 2 usage/invalid profile · 3 TV differs from the profile · 4 check failed"
    ),
    "Run {run} · perfil {profile} · acción {action}{dry}": "Run {run} · profile {profile} · action {action}{dry}",
    "Hecho · {path}": "Done · {path}",
    "Conectado a {serial}": "Connected to {serial}",
    "TV verificada: {name}": "TV verified: {name}",
    "Rollback listo antes de tocar nada: {path}": "Rollback ready before touching anything: {path}",
    "Aplicando {count} cambios en un único lote…": "Applying {count} changes in a single batch…",
    "{count} cambios aplicados y verificados ({seconds:.1f} s)": (
        "{count} changes applied and verified ({seconds:.1f} s)"
    ),
    "Faltan --profile y --action": "--profile and --action are required",
    "Nombre de perfil inválido: {profile}": "Invalid profile name: {profile}",
    "Indica la TV con --serial <ip:puerto> o la variable TV_SERIAL": (
        "Name the TV with --serial <ip:port> or the TV_SERIAL variable"
    ),
    "No existe el perfil: {path}": "Profile not found: {path}",
    "Acción desconocida: {action}": "Unknown action: {action}",
    "Estado ORIGINAL de la TV guardado en {path}": "ORIGINAL state of the TV saved in {path}",
    "La TV no coincide con el perfil: {prop}='{got}' (esperado '{want}')": (
        "The TV does not match the profile: {prop}='{got}' (expected '{want}')"
    ),
    "{keyboard} es el teclado activo de esta TV: no se puede quitar": (
        "{keyboard} is this TV's active keyboard: it cannot be removed"
    ),
    "El lote se interrumpió; reconectando para comprobar el estado real": (
        "The batch was interrupted; reconnecting to check the real state"
    ),
    "{bad} cambios sin aplicar. Para deshacer: run.py motor --profile {profile} --action rollback": (
        "{bad} changes not applied. To undo: run.py engine --profile {profile} --action rollback"
    ),
    "Revirtiendo run {run}…": "Rolling back run {run}…",
    "Run {run} revertido y verificado": "Run {run} rolled back and verified",
    "Sin cambios: la TV ya cumple el perfil": "No changes: the TV already matches the profile",
    "Verificación: {key} = '{got}' (esperado '{want}')": "Check: {key} = '{got}' (expected '{want}')",
    "No hay rollback para el run '{run}' en {path}": "No rollback for run '{run}' in {path}",
    "No hay runs pendientes de revertir en {path}": "No runs left to roll back in {path}",
    "Rollback interrumpido; reconectando para comprobar el estado": (
        "Rollback interrupted; reconnecting to check the state"
    ),
    "Rollback de {run} incompleto ({bad} diferencias). Es idempotente: vuelve a lanzarlo": (
        "Rollback of {run} incomplete ({bad} differences). It is idempotent: run it again"
    ),
    "Falta el valor de {arg}": "Missing value for {arg}",
    "Dry-run: plan en {path}; la TV no se ha tocado": "Dry run: plan in {path}; the TV was not touched",
    "Dry-run: la TV no se ha tocado": "Dry run: the TV was not touched",
    "Se desharía el run {run}:": "Run {run} would be undone:",
    "Opción desconocida: {arg}": "Unknown option: {arg}",
    # ---- launcher
    "El launcher vuelve solo tras un cierre forzado (GuardRevival, permisos de ajustes e historial de uso)": (
        "The launcher comes back by itself after a force stop (GuardRevival, settings and usage access)"
    ),
    "Esperando a que el inicio esté delante para no interrumpir lo que se está viendo…": (
        "Waiting for the home screen to be in front, so nothing being watched is interrupted…"
    ),
    "La tele ya tiene estos mismos APK: no se instala nada": "The TV already has these same APKs: nothing to install",
    "No se pudo dar al launcher los permisos de ajustes e historial de uso ni activar GuardRevival": (
        "Could not give the launcher settings and usage access, nor enable GuardRevival"
    ),
    "Si el DNS privado deja de responder, la tele usa el de la red hasta que vuelva": (
        "If the private DNS stops answering, the TV uses the network's own until it is back"
    ),
    "Sin permiso para el DNS de reserva: si el DNS privado cae, la tele se queda sin internet": (
        "No permission for the fallback DNS: if the private DNS goes down, the TV is left without internet"
    ),
    "Remote Access enciende y apaga la depuración por red sin pasar por Opciones para desarrolladores": (
        "Remote Access switches network debugging on and off without going through Developer options"
    ),
    "Sin permiso para Remote Access: su botón abrirá Opciones para desarrolladores": (
        "No permission for Remote Access: its button will open Developer options"
    ),
    (
        " (firmada con otra clave: para instalarla habría que desinstalar la actual y se borrarían sus"
        " datos; no se hace sin que lo decida la persona)"
    ): (
        " (signed with another key: installing it would mean uninstalling the current one, which deletes its data;"
        " this is not done unless the person decides it)"
    ),
    "instala o actualiza las apps del perfil, verificadas, sin tocar lo que ya tiene la tele": (
        "installs or updates the profile's apps, verified, without touching what the TV already has"
    ),
    "apps a instalar (por defecto, las de apps.conf)": "apps to install (default: those in apps.conf)",
    "Este perfil no pide ninguna app": "This profile asks for no apps",
    "App desconocida: {app}": "Unknown app: {app}",
    "Falló la instalación de {pkg}{hint}: {said}": "Installing {pkg} failed{hint}: {said}",
    "Instalado {pkg} con arranque automático permitido": "Installed {pkg} with auto start allowed",
    "Instalado {pkg}": "Installed {pkg}",
    "cleanyourtv en {commit} con {count} parches (rama tv-opt-{profile})": (
        "cleanyourtv at {commit} with {count} patches (branch tv-opt-{profile})"
    ),
    "Compilando {module}": "Building {module}",
    "Compilado y guardado en caché ({fingerprint})": "Built and cached ({fingerprint})",
    "No se pudo poner cleanyourtv en {commit}": "Could not check out cleanyourtv at {commit}",
    "Los parches no aplican sobre {commit}: {detail}": "The patches do not apply on {commit}: {detail}",
    "Falló la compilación de {module}": "Building {module} failed",
    "Falta launcher/patches/BASE ({path})": "launcher/patches/BASE is missing ({path})",
    "{path}: se espera «url commit»": '{path}: expected "url commit"',
    "No se pudo clonar {url}": "Could not clone {url}",
    "APK en caché ({fingerprint}): no hace falta compilar": "APKs cached ({fingerprint}): no build needed",
    "{where}: se espera «carpeta paquete»": '{where}: expected "folder package"',
    "Tema enviado: {sent} de {total} archivos (los demás ya estaban)": (
        "Theme sent: {sent} of {total} files (the rest were already there)"
    ),
    "Inicio reiniciado con el tema": "Home screen restarted with the theme",
    "No hay config.json en {path}": "No config.json in {path}",
    "{path} no es un objeto JSON de claves del tema: el launcher lo ignoraría": (
        "{path} is not a JSON object of theme keys: the launcher would ignore it"
    ),
    "El tema de la tele ya es este: no se envía nada": "The TV already has this theme: nothing sent",
    "La tele no aceptó {names}": "The TV did not accept {names}",
    "La tele rechazó una orden al reiniciar el inicio: {detail}": (
        "The TV refused a command while restarting the home screen: {detail}"
    ),
    "No se pudo leer la lista de servicios de accesibilidad": "Could not read the list of accessibility services",
    "No se pudo saber el usuario de la tele": "Could not tell the TV's current user",
    "El inicio se reinició, pero los botones del mando no quedaron activos: mira Accesibilidad": (
        "The home screen restarted, but the remote's buttons did not stay active: check Accessibility"
    ),
    "{path} no es válido": "{path} is not valid",
    "No se pudo leer de la tele {path}": "Could not read {path} from the TV",
    "Los APK no llevan todos la misma firma": "The APKs are not all signed with the same key",
    "Descargo {name}": "Downloading {name}",
    "{name} no es el fijado en launcher/prebuilt.json: no se instala": (
        "{name} is not the one pinned in launcher/prebuilt.json: not installing it"
    ),
    "Launcher ya compilado ({id}), comprobado": "Ready-made launcher ({id}), verified",
    "El launcher de esta tele lleva otra firma: se compila aquí con la de este ordenador": (
        "The launcher on this TV is signed with another key: building it here with this computer's"
    ),
    "{path} no es JSON válido": "{path} is not valid JSON",
    "No se pudo subir {name}": "Could not upload {name}",
    "Nombre de fondo no admitido: {name} (letras, cifras, «.», «_» y «-»)": (
        'Wallpaper name not allowed: {name} (letters, digits, ".", "_" and "-")'
    ),
    # ---- medir
    "nativo": "native",
    "sistema": "system",
    "persistente": "persistent",
    "servicio persistente": "persistent service",
    "en pantalla": "on screen",
    "visible": "visible",
    "perceptible": "perceptible",
    "servicio": "service",
    "anterior": "previous",
    "inicio": "home",
    "en caché": "cached",
    "# Rendimiento · {profile} · {taken}": "# Performance · {profile} · {taken}",
    "| Medida | Valor |": "| Measure | Value |",
    "| Memoria disponible | {available} de {total} ({pct} %) |": (
        "| Available memory | {available} of {total} ({pct}%) |"
    ),
    "| Memoria de intercambio en uso | {used} de {total} |": "| Swap in use | {used} of {total} |",
    "| CPU ocupada (1 s) | {pct} % de {cores} núcleos |": "| CPU busy (1 s) | {pct}% of {cores} cores |",
    "| Carga media (1, 5 y 15 min) | {a} · {b} · {c} |": "| Load average (1, 5 and 15 min) | {a} · {b} · {c} |",
    "| Procesos | {tasks} |": "| Processes | {tasks} |",
    "| Paquetes activos | {enabled} de {total} ({third} de terceros) |": (
        "| Enabled packages | {enabled} of {total} ({third} third-party) |"
    ),
    "| Almacenamiento usado | {pct} % |": "| Storage used | {pct}% |",
    "| Encendida desde hace | {hours} h |": "| Up for | {hours} h |",
    "| Rastreadores y anuncios que pasan | {open} de {total} |": (
        "| Trackers and ads that get through | {open} of {total} |"
    ),
    "Rastreadores y anuncios que pasan: {before} → {after} de {total}": (
        "Trackers and ads that get through: {before} → {after} of {total}"
    ),
    "## Lo que más CPU usa": "## Busiest CPU users",
    "| Proceso | CPU |": "| Process | CPU |",
    "## Lo que más memoria usa": "## Biggest memory users",
    "| Proceso | Estado | Memoria (PSS) |": "| Process | State | Memory (PSS) |",
    "| {name} | {pct} % |": "| {name} | {pct}% |",
    "Medido en {seconds} s, solo leyendo.": "Measured in {seconds} s, read only.",
    "Memoria disponible: {before} → {after} ({diff})": "Available memory: {before} → {after} ({diff})",
    "Intercambio en uso: {before} → {after} ({diff})": "Swap in use: {before} → {after} ({diff})",
    "CPU ocupada: {before} % → {after} %": "CPU busy: {before}% → {after}%",
    "Procesos: {before} → {after} ({diff})": "Processes: {before} → {after} ({diff})",
    "Paquetes activos: {before} → {after} ({diff})": "Enabled packages: {before} → {after} ({diff})",
    "Comparado con la medida anterior ({stamp}):": "Compared with the previous measurement ({stamp}):",
    "Guardado en {path}": "Saved in {path}",
    # ---- plan y foto
    "Plan: {count} cambios": "Plan: {count} changes",
    "{pkg} no está en esta TV; se omite": "{pkg} is not on this TV; skipped",
    "{pkg} no está en esta TV; se omite {op}": "{pkg} is not on this TV; {op} skipped",
    "(ahora: {state})": "(now: {state})",
    "(sin definir)": "(unset)",
    "propiedad": "property",
    "No se pudo crear un directorio de run en {path}": "Could not create a run folder in {path}",
    "Snapshot guardado: {path} ({seconds:.1f} s)": "Snapshot saved: {path} ({seconds:.1f} s)",
    "Snapshot incompleto en {path}: falta {missing}": "Incomplete snapshot in {path}: {missing} is missing",
    "No se pudo leer el estado de la TV (¿conexión caída?)": "Could not read the TV's state (connection lost?)",
    # ---- run.py
    "Indica la tele con --serial <ip:puerto> o la variable TV_SERIAL": (
        "Name the TV with --serial <ip:port> or the TV_SERIAL variable"
    ),
    "Launcher, complementos y tema del perfil {profile} al día": (
        "Launcher, add-ons and theme of profile {profile} up to date"
    ),
    "tv-opt: conectar, limpiar y optimizar teles": "tv-opt: connect, debloat and tune TVs",
    "orden": "command",
    "PERFIL": "PROFILE",
    "compara las medidas de antes y de después de los cambios y escribe results.md para compartir": (
        "compares the measurements before and after the changes and writes results.md to share"
    ),
    # ---- resultados
    "No hay cambios en vigor: aplica el perfil con el motor antes de sacar resultados": (
        "No changes in effect: apply the profile with the engine before getting results"
    ),
    "No hay medidas después del último cambio ({date}): mide con run.py medir, con la tele en reposo en el inicio": (
        "No measurements after the last change ({date}): measure with run.py measure, with the TV idle at home"
    ),
    "No hay ninguna medida de antes de los cambios: la próxima vez, mide antes de aplicar": (
        "There is no measurement from before the changes: next time, measure before applying"
    ),
    "Medida de antes de los cambios guardada: {path}": "Measurement from before the changes saved: {path}",
    "No se pudo tomar la medida de antes ({detail}); sigo sin ella": (
        "Could not take the measurement from before ({detail}); carrying on without it"
    ),
    "el motor: foto, auditoría, plan, aplicar y deshacer (motor --help)": (
        "the engine: snapshot, audit, plan, apply and undo (engine --help)"
    ),
    "mide el rendimiento de la tele sin tocar nada": "measures the TV's performance without touching anything",
    "perfil de la tele (carpeta de profiles/)": "the TV's profile (folder in profiles/)",
    "ip:puerto de la tele (por defecto, la variable TV_SERIAL)": "the TV's ip:port (default: the TV_SERIAL variable)",
    "instala el launcher (ya compilado, o compilándolo aquí), los complementos y el tema": (
        "installs the launcher (ready-made, or built here), the add-ons and the theme"
    ),
    "compila sin tocar la tele": "builds without touching the TV",
    "recompila y reinstala aunque no haya cambios": "rebuilds and reinstalls even without changes",
    "La tele no coincide con el perfil: {prop}='{got}' (esperado '{want}')": (
        "The TV does not match the profile: {prop}='{got}' (expected '{want}')"
    ),
    "Compilado (sin instalar)": "Built (not installed)",
    "Define TV_SERIAL (ip:puerto)": "Set TV_SERIAL (ip:port)",
    "No encuentro Git Bash: instala Git for Windows o indica su ruta en TVOPT_BASH": (
        "Git Bash not found: install Git for Windows or give its path in TVOPT_BASH"
    ),
    "No encuentro bash en el PATH": "bash not found in the PATH",
    # ---- perfiles
    "{where}: sobran campos: {extra}": "{where}: extra fields: {extra}",
    "{where}: nombre de paquete inválido: {pkg}": "{where}: invalid package name: {pkg}",
    "{where}: método inválido '{method}' (disable|uninstall)": "{where}: invalid method '{method}' (disable|uninstall)",
    "{where}: {pkg} está protegido (lib/protected.list)": "{where}: {pkg} is protected (lib/protected.list)",
    "{where}: {name} repetido": "{where}: {name} repeated",
    "{where}: se espera «namespace clave valor»": '{where}: expected "namespace key value"',
    "{where}: namespace inválido: {ns}": "{where}: invalid namespace: {ns}",
    "{where}: clave inválida: {key}": "{where}: invalid key: {key}",
    "{where}: valor con caracteres no permitidos: {value}": "{where}: value with characters not allowed: {value}",
    "{where}: se espera «paquete OPERACIÓN modo»": '{where}: expected "package OPERATION mode"',
    "{where}: operación inválida: {op}": "{where}: invalid operation: {op}",
    "{where}: modo inválido '{mode}' ({modes})": "{where}: invalid mode '{mode}' ({modes})",
    "{where}: se espera «propiedad valor»": '{where}: expected "property value"',
    "{where}: solo se admiten log.tag.<etiqueta> y persist.log.tag.<etiqueta>: {name}": (
        "{where}: only log.tag.<tag> and persist.log.tag.<tag> are allowed: {name}"
    ),
    "{where}: nivel inválido '{value}' (V, D, I, W, E, F o S)": (
        "{where}: invalid level '{value}' (V, D, I, W, E, F or S)"
    ),
    "Falta {path}": "{path} is missing",
    "{path}: MATCH_PROP inválido": "{path}: invalid MATCH_PROP",
    "{where}: se espera CLAVE=valor": "{where}: expected KEY=value",
    "{path}: falta {key}": "{path}: {key} is missing",
    # ---- datos privados
    "token de GitHub": "GitHub token",
    "clave de AWS": "AWS key",
    "El wifi de esta tele lo guardó su asistente de instalación, y al quitarlo se borraría la red. "
    "En la tele: Ajustes > Red, olvida el wifi y vuelve a conectarlo. Después, repite esta orden": (
        "This TV's Wi-Fi was saved by its setup wizard, and removing it would delete the network. "
        "On the TV: Settings > Network, forget the Wi-Fi and join it again. Then run this command again"
    ),
    "clave privada": "private key",
    "escribe el perfil de un modelo nuevo a partir de los casos anteriores": (
        "writes a new model's profile from earlier cases"
    ),
    "ip:puerto de la tele (por defecto, la última detectada)": "the TV's ip:port (default: the last one detected)",
    "Ya hay un perfil para esta tele: {profile}": "This TV already has a profile: {profile}",
    "Perfil escrito en {path}; en la tele no se ha cambiado nada": (
        "Profile written to {path}; nothing has changed on the TV"
    ),
    "La tele no ha dicho qué modelo es ({prop} vacío): no se escribe el perfil": (
        "The TV did not say which model it is ({prop} is empty): no profile written"
    ),
    "No hay ningún perfil de este sistema del que partir": "There is no profile of this system to start from",
    "Falta adb, y Google no lo publica para este procesador. Instálalo con: sudo apt install adb": (
        "adb is missing, and Google does not publish it for this processor. Install it with: sudo apt install adb"
    ),
    "Busca datos privados en los archivos del repo": "Looks for private data in the repo's files",
    "reglas propias, una expresión regular por línea": "your own rules, one regular expression per line",
    "Sin datos privados": "No private data",
    "{count} posibles datos privados": "{count} possible private data",
    "archivo que no se comparte": "file that is never shared",
    "correo": "e-mail",
    "IP privada": "private IP",
    # ---- tools/casa_probe.py
    "; olvidado: {roles}": "; forgotten: {roles}",
    "Enviado a Casa: {roles}{forgotten}; avisos encima de todo permitidos": (
        "Sent to Casa: {roles}{forgotten}; alerts over everything allowed"
    ),
    "QR listo: {path}": "QR ready: {path}",
    "No se escaneó el QR en 3 minutos.": "The QR code was not scanned within 3 minutes.",
    "Escuchando {seconds} s desde {time}": "Listening for {seconds} s from {time}",
    "Me niego a guardar datos de la cuenta dentro del repo: {path}": (
        "Refusing to save account data inside the repo: {path}"
    ),
    "Indica la tele con la variable TV_SERIAL (ip:puerto)": "Name the TV with the TV_SERIAL variable (ip:port)",
    "La tele no aceptó la orden: {detail}": "The TV did not accept the command: {detail}",
    "Tuya no dio el QR: {detail}": "Tuya did not give a QR code: {detail}",
    "No hay ningún aparato llamado «{name}»": 'No device called "{name}"',
    "Falta su clave local o su IP en casa: ejecuta devices y scan antes": (
        "Its local key or home IP is missing: run devices and scan first"
    ),
    "El aparato no respondió en local (¿versión de protocolo o clave?)": (
        "The device did not answer locally (protocol version or key?)"
    ),
    "Falta «{name}» con clave, IP y versión: ejecuta devices y scan antes": (
        '"{name}" with key, IP and version is missing: run devices and scan first'
    ),
    "Casa admite hasta {n} puertas": "Casa takes up to {n} doors",
    "Falta «{name}» en aparatos.json: ejecuta devices antes": '"{name}" is not in aparatos.json: run devices first',
    "«{text}» es demasiado largo para el aviso (30 letras como mucho)": (
        '"{text}" is too long for the message (30 characters at most)'
    ),
    "Sesión guardada.": "Session saved.",
    "Sesión de la tele enviada a Casa.": "The TV's session was sent to Casa.",
    "encendido": "on",
    "apagado": "off",
    """Uso:
  casa_probe.py login <código>   código de usuario de Smart Life (Yo > Ajustes > Cuenta y seguridad); deja qr.png
                                 y espera hasta 3 min a que se escanee con la app
  casa_probe.py devices          lista los aparatos y los guarda en aparatos.json
  casa_probe.py scan             busca los aparatos en la red de casa: IP local y versión del protocolo LAN
  casa_probe.py listen [seg]     muestra lo que llega por MQTT (puerta, gas, enchufes) durante seg (120)
  casa_probe.py toggle <nombre>  enciende o apaga en local un enchufe, por su nombre en la app
  casa_probe.py push             pasa a la tele (complemento Casa, por ADB) los aparatos de roles.json y le da permiso
                                 para mostrar avisos encima de todo; entorno ADB y TV_SERIAL como run.py
  casa_probe.py tv-login <código> abre una sesión de la nube solo para la tele (QR nuevo) y se la pasa; el PC no la
                                 guarda

roles.json (en CASA_DIR, fuera del repo): papel en Casa → nombre en Smart Life, p. ej.
  {"luz": "Luz Salón", "calefactor": "Calefactor", "gas": "Gas sensor", "clima": "…", "puerta": "…"}
  Varias puertas, cada una con la casa y el nombre que dirá el aviso (en vez de "puerta"):
  {"puertas": [{"aparato": "<nombre en Smart Life>", "casa": "<casa>", "nombre": "<puerta>"}, …]}
""": """Usage:
  casa_probe.py login <code>     Smart Life user code (Me > Settings > Account and Security); leaves qr.png
                                 and waits up to 3 min for the app to scan it
  casa_probe.py devices          lists the devices and saves them in aparatos.json
  casa_probe.py scan             finds the devices on the home network: local IP and LAN protocol version
  casa_probe.py listen [sec]     shows what arrives over MQTT (door, gas, plugs) for sec seconds (120)
  casa_probe.py toggle <name>    switches a plug on or off locally, by its name in the app
  casa_probe.py push             sends the devices in roles.json to the TV (Casa add-on, over ADB) and lets it
                                 show alerts over everything; ADB and TV_SERIAL environment as in run.py
  casa_probe.py tv-login <code>  opens a cloud session for the TV only (new QR code) and hands it over; the PC
                                 does not keep it

roles.json (in CASA_DIR, outside the repo): role in Casa → name in Smart Life, e.g.
  {"luz": "Living room light", "calefactor": "Heater", "gas": "Gas sensor", "clima": "…", "puerta": "…"}
  Several doors, each with the home and name its message says (instead of "puerta"):
  {"puertas": [{"aparato": "<name in Smart Life>", "casa": "<home>", "nombre": "<door>"}, …]}
""",
    # ---- tools/tcl_channels.py
    "No encuentro el cursor en el editor de canales": "Cannot find the cursor in the channel editor",
    "{channels} canales leídos · {swaps} intercambios pendientes": "{channels} channels read · {swaps} swaps pending",
    "«{name}» no está en la TV (o no quedan más copias) para el dial {dial}": (
        '"{name}" is not on the TV (or no copies are left) for dial {dial}'
    ),
    "Comprobación final: quedan {left}; replanifico": "Final check: {left} left; planning again",
    "El orden no ha quedado como el mapa: no oculto nada": "The order does not match the map: nothing is hidden",
    "ocultar {dial} {name}: {result}": "hide {dial} {name}: {result}",
    "{dial} {name} ya estaba oculto": "{dial} {name} was already hidden",
    "OK (comprobado)": "OK (checked)",
    "sin confirmar": "not confirmed",
    """Uso:  python tools/tcl_channels.py <mapa.txt> [--dry-run] [--check-every N]
  --check-every N: lee la pantalla solo cada N intercambios (10 por defecto); los demás van a ciegas
  con movimientos deterministas, y al final una lectura completa replanifica lo que falte.
  mapa.txt: un nombre por línea, en el orden deseado (los nombres repetidos se repiten); «!» delante
  oculta ese canal. Los canales que no aparezcan quedan detrás, en su orden actual. Las radios
  (diales ≥ 1000) no se tocan.
Entorno: ADB (ruta a adb), TV_SERIAL (ip:puerto).
""": """Usage:  python tools/tcl_channels.py <map.txt> [--dry-run] [--check-every N]
  --check-every N: reads the screen only every N swaps (10 by default); the rest go blind with
  deterministic moves, and a full read at the end plans whatever is left again.
  map.txt: one name per line, in the order you want (repeated names repeat); "!" in front hides that
  channel. Channels left out stay behind, in their current order. Radio stations (dials ≥ 1000) are
  not touched.
Environment: ADB (path to adb), TV_SERIAL (ip:port).
""",
    # ---- Casa con Home Assistant (run.py casa)
    "Casa con Home Assistant: conectar, descubrir, enviar y probar el timbre": (
        "Casa with Home Assistant: connect, discover, send and test the doorbell"
    ),
    "ACCIÓN": "ACTION",
    "conectar, descubrir, enviar o probar": "connect, discover, send or test",
    "Dirección de Home Assistant (p. ej. http://192.168.1.10:8123): ": (
        "Home Assistant address (e.g. http://192.168.1.10:8123): "
    ),
    "Token de larga duración (no se ve al escribirlo): ": "Long-lived access token (hidden as you type): ",
    "Conectado a Home Assistant {version}; guardado en {path}": (
        "Connected to Home Assistant {version}; saved in {path}"
    ),
    "Ya tenías papeles: la propuesta va aparte, en {path}; pasa a ha.json lo que quieras": (
        "You already had roles: the proposal is saved apart, in {path}; copy what you want into ha.json"
    ),
    "Propuesta guardada en {path}:": "Proposal saved in {path}:",
    "Revísala antes de enviarla: quita lo que no quieras y mira qué abre cada timbre": (
        "Check it before sending it: remove what you don't want and look at what each doorbell opens"
    ),
    "conectada": "connected",
    "aún sin conectar (la tele tiene que llegar a la dirección)": "not connected yet (the TV must reach the address)",
    "Casa tiene la configuración ({doorbells} timbres); Home Assistant: {linked}": (
        "Casa has the configuration ({doorbells} doorbells); Home Assistant: {linked}"
    ),
    "Timbre simulado en la tele: debería salir el aviso (Atrás lo cierra)": (
        "Test ring sent to the TV: the doorbell card should show (Back closes it)"
    ),
    "La dirección de Home Assistant es la raíz, p. ej. http://192.168.1.10:8123 (no {url})": (
        "Home Assistant's address is the server's root, e.g. http://192.168.1.10:8123 (not {url})"
    ),
    "Home Assistant rechazó el token: crea uno nuevo en tu perfil, Seguridad": (
        "Home Assistant refused the token: create a new one in your profile, Security"
    ),
    "Home Assistant respondió {code} a {path}": "Home Assistant answered {code} to {path}",
    "No llego a Home Assistant en {url}: {detail}": "Can't reach Home Assistant at {url}: {detail}",
    "  {role}: {entity} ({name})": "  {role}: {entity} ({name})",
    "llamada {entity}": "ring {entity}",
    "movimiento {entity}": "motion {entity}",
    "cámara {entity}": "camera {entity}",
    "abre {entity}": "opens {entity}",
    "  timbre «{name}»: {parts}": '  doorbell "{name}": {parts}',
    "Falta conectar con Home Assistant: run.py casa conectar": "Connect to Home Assistant first: run.py home connect",
    "No hay nada que enviar: run.py casa descubrir propone los papeles": (
        "Nothing to send: run.py home discover proposes the roles"
    ),
    "Casa no aceptó la configuración (¿Casa instalada y al día?): {detail}": (
        "Casa did not take the configuration (is Casa installed and up to date?): {detail}"
    ),
    # ---- juegos del PC en la tele (tools/pc_monitors.py, tools/sunshine_apps.py, tools/stream_fps.py)
    """Uso:  python tools/pc_monitors.py status | off | on | toggle | pad  [pantalla]
  status: lo que dice cada monitor (modo de energía y los modos que anuncia). Tarda unos segundos por monitor.
  off, on: apaga o enciende.
  toggle: apaga si hay alguno encendido; si no, enciende. Para un atajo de teclado.
  pad: como toggle, pero solo apaga si hay un aparato conectado a Sunshine. Para un botón del mando.
  pantalla: solo ese monitor, con el nombre que da status (el que acaba en DISPLAY1, DISPLAY2…).
""": """Usage:  python tools/pc_monitors.py status | off | on | toggle | pad  [display]
  status: what each monitor reports (power mode and the modes it announces). Takes a few seconds per monitor.
  off, on: turns them off or on.
  toggle: turns them off if any is on; otherwise turns them on. For a keyboard shortcut.
  pad: like toggle, but it only turns them off while a device is connected to Sunshine. For a controller button.
  display: only that monitor, by the name status gives (the one ending in DISPLAY1, DISPLAY2…).
""",
    "Solo funciona en Windows": "Windows only",
    "no anuncia D6": "does not announce D6",
    "energía": "power",
    "orden aceptada": "command accepted",
    "el monitor no la acepta": "the monitor does not accept it",
    """Uso:  python tools/sunshine_apps.py [--extra juegos.json] [carpeta]
  carpeta: donde se dejan apps.json y covers/ (por defecto, .tv-opt/sunshine en tu carpeta personal).
  --extra juegos.json: juegos que no son de Steam ni de Epic. Una lista de objetos con «name», «exe» (la ruta
  entera al ejecutable) y, si quieres carátula, «steam» (el número del juego en la tienda de Steam).
""": """Usage:  python tools/sunshine_apps.py [--extra games.json] [folder]
  folder: where apps.json and covers/ are written (by default, .tv-opt/sunshine in your home folder).
  --extra games.json: games that are neither on Steam nor on Epic. A list of objects with "name", "exe" (the
  full path to the executable) and, for cover art, "steam" (the game's number in the Steam store).
""",
    "{name}: no encuentro {exe}; se queda sin ficha": "{name}: {exe} not found; it gets no tile",
    "{name}: sin carátula": "{name}: no cover art",
    "{count} fichas en {path}": "{count} tiles in {path}",
    """Uso:  python tools/stream_fps.py <segundos>
Entorno: TV_SERIAL (ip:puerto de la tele), ADB (ruta a adb).
""": """Usage:  python tools/stream_fps.py <seconds>
Environment: TV_SERIAL (the TV's ip:port), ADB (path to adb).
""",
    "Moonlight no está transmitiendo en {serial}: abre un juego en la tele y repite": (
        "Moonlight is not streaming on {serial}: open a game on the TV and try again"
    ),
    "hora      fps   a tiempo  dobles  peores  max(ms)  GPU%  codif%": (
        "time      fps    on time  double   worse  max(ms)  GPU%    enc%"
    ),
    "sin fotogramas nuevos (imagen parada o transmisión cerrada)": "no new frames (still picture or stream closed)",
    "No se presentó ningún fotograma": "No frame was presented",
    "{frames} fotogramas en {seconds:.0f} s: media de {fps:.1f} por segundo": (
        "{frames} frames in {seconds:.0f} s: {fps:.1f} per second on average"
    ),
    "a tiempo {ok:.1f} % · repetidos una vez {double:.2f} % · huecos mayores {worse:.2f} % · peor hueco {gap:.0f} ms": (
        "on time {ok:.1f}% · repeated once {double:.2f}% · longer gaps {worse:.2f}% · worst gap {gap:.0f} ms"
    ),
    "gráfica del PC: media {mean:.0f} %, máximo {top} % · codificador, máximo {encoder} %": (
        "PC graphics card: {mean:.0f}% on average, {top}% at most · encoder, {encoder}% at most"
    ),
    "avisos de Sunshine en ese rato: {count}": "Sunshine warnings in that time: {count}",
    # ---- tools/pc_games_setup.py
    """Uso:  python tools/pc_games_setup.py [--install] sunshine | android | webos | tizen | windows | all
  sunshine: Sunshine para el PC de los juegos (instalador de Windows).
  android:  Moonlight para Android TV, Google TV y Fire TV. Con --install y TV_SERIAL (ip:puerto), lo instala por ADB.
  webos:    Moonlight TV para teles LG.
  tizen:    Moonlight para teles Samsung de 2020 en adelante.
  windows:  Moonlight para otro PC con Windows.
  all:      todos.
Se pueden pedir varios. Los archivos quedan en .tv-opt/pc-games dentro de tu carpeta personal.
""": """Usage:  python tools/pc_games_setup.py [--install] sunshine | android | webos | tizen | windows | all
  sunshine: Sunshine for the gaming PC (Windows installer).
  android:  Moonlight for Android TV, Google TV and Fire TV. With --install and TV_SERIAL (ip:port), installs over ADB.
  webos:    Moonlight TV for LG TVs.
  tizen:    Moonlight for Samsung TVs from 2020 on.
  windows:  Moonlight for another Windows PC.
  all:      all of them.
You can ask for several. The files are kept in .tv-opt/pc-games in your home folder.
""",
    "Ábrelo en el PC de los juegos para instalarlo (pide permiso de administrador)": (
        "Open it on the gaming PC to install it (it asks for administrator rights)"
    ),
    "Para instalarlo en la tele: repite con --install y TV_SERIAL (ip:puerto)": (
        "To install it on the TV: run again with --install and TV_SERIAL (ip:port)"
    ),
    "Se instala con el modo desarrollador de LG: docs/guides/pc-games.es.md": (
        "It is installed with LG's Developer Mode: docs/guides/pc-games.md"
    ),
    "Se instala con el modo desarrollador de Samsung: docs/guides/pc-games.es.md": (
        "It is installed with Samsung's Developer Mode: docs/guides/pc-games.md"
    ),
    "Ábrelo en el otro PC para instalarlo": "Open it on the other PC to install it",
    "GitHub no respondió para {repo}: {detail}": "GitHub did not answer for {repo}: {detail}",
    "{repo} no publica ahora un archivo con huella que encaje con {pattern}": (
        "{repo} does not currently publish a file with a fingerprint matching {pattern}"
    ),
    "{kind}: ya estaba, {path}": "{kind}: already there, {path}",
    "La huella de {name} no es la que publica GitHub: no se guarda": (
        "The fingerprint of {name} is not the one GitHub publishes: it is not kept"
    ),
    "{kind}: bajado y comprobado, {path}": "{kind}: downloaded and checked, {path}",
    "Paquetes, ajustes, permisos, registro y botones: como pide el perfil": (
        "Packages, settings, permissions, logging and buttons: as the profile asks"
    ),
    "No se pudo leer la lista de paquetes de la tele": "Could not read the TV's package list",
    "No se pudo leer el permiso {op} de {pkg}": "Could not read permission {op} of {pkg}",
    "No se pudo leer la tele: {detail}": "Could not read the TV: {detail}",
    "Launcher limpio": "Clean launcher",
    "Remote Access: abre y cierra la depuración por red con dos OK": (
        "Remote Access: switches network debugging on and off with OK twice"
    ),
    "Remote Access: sin permiso para abrir y cerrar la depuración (run.py launcher)": (
        "Remote Access: no permission to switch debugging on and off (run.py launcher)"
    ),
    "Remote Access está oculto en el inicio (hidden_apps)": "Remote Access is hidden on the home screen (hidden_apps)",
    "Complemento {pkg}": "Add-on {pkg}",
    "{name}: instalado": "{name}: installed",
    "{name}: sin instalar (run.py launcher)": "{name}: not installed (run.py launcher)",
    "Fire OS: el inicio de serie se redirige": "Fire OS: the stock home is redirected",
    "El inicio es el launcher limpio": "The home is the clean launcher",
    "El inicio no es el launcher limpio (ahora: {home})": "The home is not the clean launcher (now: {home})",
    "App {app}: sin instalar (run.py apps)": "App {app}: not installed (run.py apps)",
    "App {app}: instalada": "App {app}: installed",
    "no se pudo leer el número de versión": "could not read the version number",
    "App {app}: no se pudo comprobar la última versión ({e})": "App {app}: could not check the newest version ({e})",
    "App {app}: hay una versión más nueva: {new} (instalada: {old})": (
        "App {app}: there is a newer version: {new} (installed: {old})"
    ),
    "ADB abierto: ciérralo al terminar si así se decidió": "ADB is open: close it when finished if so decided",
    "comprueba qué le falta a la tele de lo que pide el perfil, sin tocar nada": (
        "checks what the TV still lacks of what the profile asks for, changing nothing"
    ),
    "también lo opcional (packages.caution)": "also the optional ones (packages.caution)",
    # ---- cualquier ordenador
    "No se pudo leer la copia que lleva la tele ({detail}): sigo con la de este ordenador": (
        "Could not read the copy the TV carries ({detail}): carrying on with this computer's"
    ),
    "La tele no se queda con su copia ({detail}): solo se podrá deshacer aquí": (
        "The TV does not keep its copy ({detail}): it can only be undone from here"
    ),
    "Copia para deshacer guardada también en la tele: sirve desde cualquier ordenador": (
        "Undo copy saved on the TV too: it works from any computer"
    ),
    "Hay copias de esta tele, que la dejan más exacta: antes, --action rollback --all": (
        "This TV has backups, which restore it more exactly: first, --action rollback --all"
    ),
    "desinstala el inicio limpio y sus complementos, con el inicio de serie ya de vuelta": (
        "uninstalls the clean home and its add-ons, once the stock home is back"
    ),
    "El inicio de serie no está de vuelta: antes, run.py stock-home on": (
        "The stock home is not back: first, run.py stock-home on"
    ),
    "No se pudo desinstalar {pkg}: {said}": ("Could not uninstall {pkg}: {said}"),
    "Desinstalado {pkg}": ("Uninstalled {pkg}"),
}

# Los textos propios de argparse, en español (en inglés salen tal cual).
ARGPARSE_ES: dict[str, str] = {
    "usage: ": "uso: ",
    "positional arguments": "argumentos",
    "options": "opciones",
    "show this help message and exit": "muestra esta ayuda y sale",
    "show program's version number and exit": "muestra la versión y sale",
    "the following arguments are required: %s": "faltan estos argumentos: %s",
    "unrecognized arguments: %s": "argumentos desconocidos: %s",
    "invalid choice: %(value)r (choose from %(choices)s)": "opción no válida: %(value)r (elige entre %(choices)s)",
    "expected one argument": "falta su valor",
    "argument %(argument_name)s: %(message)s": "argumento %(argument_name)s: %(message)s",
}
