"""El perfil de un modelo que no lo tiene, escrito a partir de la propia tele y de los casos anteriores.

Busca, por este orden, quién se ha visto antes en la misma situación, y de cada paquete manda el primero que lo nombra:

1. un perfil de este repositorio con la misma placa;
2. uno de la misma marca;
3. los demás perfiles, por mayoría;
4. las teles de la comunidad (community.py): las de la misma placa, las de la marca y, si no, todas.

Lo que nadie conoce no se toca: queda apuntado en packages.caution. Un «# KEEP» de un perfil gana a cualquier lista.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast

from tvopt.core.i18n import tr
from tvopt.core.log import Fail
from tvopt.core.manifests import COSTS, PKG_RE
from tvopt.core.profile import load_env
from tvopt.features.launcher.device import LAUNCHER
from tvopt.platforms.android import community
from tvopt.platforms.android.adb import Adb

LAUNCHERX = "com.google.android.apps.tv.launcherx"
SETUP_WIZARD = "com.google.android.tungsten.setupwraith"
STOCK_HOMES = (
    LAUNCHERX,
    "com.google.android.tvlauncher",
    "com.google.android.leanbacklauncher",
    "com.amazon.tv.launcher",
)
# Sin uno de estos, Android puede no volver a arrancar (la regla de tools/disable.sh de cleanyourtv), o la tele se
# queda sin teclado, entradas, mando o vídeo protegido. Ninguna lista los mete en un borrador.
_NEVER = re.compile(
    r"^(?:android|android\.ext\..*|com\.(?:google\.)?android\.(?:sdksandbox|permissioncontroller|packageinstaller"
    r"|ext\.services|ext\.shared|modulemetadata|networkstack.*|captiveportallogin|inputmethod.*)"
    r"|com\.android\.(?:location\.fused|phone|systemui|shell|settings|bluetooth.*|certinstaller|keychain|externalstorage)"
    r"|com\.google\.android\.overlay\.modules.*|com\.android\.providers\.(?!calendar$|contacts$|userdictionary$"
    r"|blockednumber$).*|com\.cltv\.mal|com\.mediatek\.(?:tis|tv\.service|tv\.agent))$"
    r"|inputmethod|\bime\b|tvinput|hdmi|\bcec\b|widevine|playready|\.drm|keymaster|factorymenu",
    re.I,
)
_LINE = re.compile(r"^(#\s*KEEP\s+)?([A-Za-z]\w*(?:\.\w+)+)([^#]*)(?:#\s*(.*))?$")
_CHIP = re.compile(r"(?:mt|rtd?|msd|hi|s9|t9)\d{3,}\w?", re.I)
# Los que son lo mismo en todas las teles, aunque cada marca les ponga su apellido.
_BY_NAME = (
    (re.compile(r"^android\.autoinstalls\."), "instala apps de socios sin preguntar"),
    (re.compile(r"health\.?connect"), "Health Connect: salud y deporte, sin uso en una tele"),
    (re.compile(r"adservices|ondevicepersonalization|federatedcompute"), "anuncios personalizados de Android"),
)
# Lo que un perfil fija para su placa: en otra, apuntaría a botones y entradas que no existen.
OWN_BOARD = (*community.BOARD_KEYS, "launch_actions", "app_labels", "app_banners", "consume_volume_keys")


@dataclass(frozen=True)
class Verdict:
    """Qué se hace con un paquete: «remove», «caution» o «keep», lo que se pierde, el motivo y quién lo dice."""

    where: str
    why: str
    cost: str = ""
    method: str = "disable"


@dataclass(frozen=True)
class Known:
    """Un perfil del repositorio, con lo que dice de cada paquete."""

    id: str
    text: str  # donde buscar la placa: nombre de la carpeta y PROFILE_NAME
    says: dict[str, Verdict]
    config: dict[str, object]
    folder: Path
    fire: bool


@dataclass(frozen=True)
class Facts:
    """Lo que se lee de la tele."""

    info: dict[str, str]  # brand, model, name, device, chip, android, abi
    installed: frozenset[str]  # sin las apps que instaló la casa
    apps: frozenset[str]  # las que se abren desde el inicio
    keyboard: str
    homes: frozenset[str] = frozenset()
    inputs: frozenset[str] = frozenset()
    bad_ops: frozenset[str] = frozenset()
    props: dict[str, str] = field(default_factory=lambda: {})


@dataclass(frozen=True)
class Draft:
    case: str  # board, brand o generic: de quién se ha sacado
    based_on: tuple[str, ...]
    brand_tvs: int  # cuántas teles de su marca hay en la comunidad
    base: Known
    same_board: bool
    verdicts: dict[str, Verdict]
    buttons: tuple[str, ...]  # app_keys: lo que abren los botones del mando en las teles como esta
    unknown: dict[str, str]  # los del fabricante que nadie conoce lo bastante: paquete → lo poco que se sabe


def says(folder: Path) -> dict[str, Verdict]:
    """Lo que dice un perfil de cada paquete, con su motivo. Un «# KEEP» gana a la otra lista."""
    found: dict[str, Verdict] = {}
    for where in ("remove", "caution"):
        path = folder / f"packages.{where}"
        for raw in path.read_text(encoding="utf-8").splitlines() if path.is_file() else []:
            hit = _LINE.match(raw.strip())
            if not hit:
                continue
            keep, name, rest, why = hit.groups()
            words = rest.split()
            if keep:
                found[name] = Verdict("keep", why or "")
            elif name not in found:
                cost = words[-1] if words and words[-1] in COSTS else ""
                found[name] = Verdict(where, why or "", cost, "uninstall" if "uninstall" in words else "disable")
    return found


def known(root: Path) -> list[Known]:
    out: list[Known] = []
    for folder in sorted(
        p for p in root.iterdir() if (p / "profile.env").is_file() and not p.name.startswith(("_", "."))
    ):
        theme = folder / "launcher" / "config.json"
        config = cast("dict[str, object]", json.loads(theme.read_text(encoding="utf-8-sig")) if theme.is_file() else {})
        text = f"{folder.name} {load_env(folder).get('PROFILE_NAME', '')}"
        out.append(Known(folder.name, text, says(folder), config, folder, folder.name.startswith("fire-tv")))
    return out


def codes(info: Mapping[str, str]) -> tuple[str, ...]:
    """Los nombres que señalan la placa (G08, MiTV-MOSR4): con alguna cifra y sin ser el chip, que comparten muchas."""
    found = (info.get(key, "") for key in ("name", "device", "model"))
    return tuple(dict.fromkeys(c for c in found if len(c) > 2 and re.search(r"\d", c) and not _CHIP.fullmatch(c)))


def names_board(text: str, info: Mapping[str, str], same_brand: bool) -> bool:
    """Si el texto nombra esta placa. Un código corto (G08) solo vale dentro de la misma marca."""
    return any(
        (same_brand or len(code) > 3) and re.search(rf"(?<![A-Za-z0-9]){re.escape(code)}(?![A-Za-z0-9])", text, re.I)
        for code in codes(info)
    )


def _same_brand(text: str, info: Mapping[str, str]) -> bool:
    brand = info.get("brand", "")
    return bool(brand) and re.search(rf"(?<![a-z0-9]){re.escape(brand)}(?![a-z0-9])", text, re.I) is not None


def _tier(profile: Known, info: Mapping[str, str]) -> int:
    """2: la misma placa; 1: la misma marca; 0: otra."""
    brand = _same_brand(profile.text, info)
    chip = info.get("chip", "")
    if names_board(profile.text, info, brand) or (brand and chip and chip.lower() in profile.text.lower()):
        return 2
    return int(brand)


def _home_of(names: Iterable[str]) -> str:
    return next((home for home in STOCK_HOMES if home in names), "")


def _stock_home(profile: Known) -> str:
    text = "".join(p.read_text(encoding="utf-8") for p in sorted(profile.folder.glob("packages.*")))
    return _home_of({home for home in STOCK_HOMES if home in text or home == profile.config.get("stock_home_redirect")})


def live_apps(profiles: Iterable[Known]) -> frozenset[str]:
    """Las apps de TV en directo que se conocen: la ventana de la TDT y, en muchas teles, la de los HDMI."""
    configs = (*(p.config for p in profiles), *(tv.config for tv in community.load().tvs))
    return frozenset(str(c["live_tv_package"]) for c in configs if c.get("live_tv_package"))


def _ours(pkg: str, ranked: list[tuple[int, Known]]) -> Verdict | None:
    """Lo que dicen los perfiles del repositorio: la placa, luego la marca y luego los demás, por mayoría."""
    for tier in (2, 1, 0):
        found = [p.says[pkg] for t, p in ranked if t == tier and pkg in p.says]
        kept = [v for v in found if v.where == "keep"]
        listed = [v for v in found if v.where != "keep"]
        if kept and (tier or len(kept) >= len(listed)):
            return kept[0]
        if listed:
            best = next((v for v in listed if v.cost), listed[0])
            careful = kept or any(v.where == "caution" for v in listed)
            return Verdict("caution" if careful else "remove", best.why, best.cost, best.method)
    return None


def _theirs(pkg: str, facts: Facts, boards: frozenset[str], brands: frozenset[str]) -> Verdict:
    """Lo que dicen las teles de la comunidad; «unknown» si no son bastantes para fiarse.

    Hace falta que alguien dijera por qué sobra, y que lo quitaran bastantes más teles de las que lo dejaron: una sola
    lista puede ser la de alguien que aún no ha visto lo que se ha roto.
    """
    data = community.load()
    off = {tv.id for tv in data.tvs if pkg in tv.off}
    kept = {tv.id for tv in data.tvs if pkg in tv.kept}
    app = pkg in facts.apps
    cost = data.costs.get(pkg, "") or ("apps" if app else "")
    why = data.why.get(pkg, "")

    def enough(among: set[str] | frozenset[str], least: int) -> bool:
        return len(off & among) >= least and len(off & among) >= (1 if app else 2) * len(kept & among)

    trusted = (enough(boards, 1) and len(off) >= 2) or enough(brands, 3) or enough(off | kept, 5)
    if not why or not (trusted or (app and off)):
        return Verdict("unknown", why, cost)
    sure = not cost and len(off) >= 3 and len(off) >= 5 * len(kept)
    return Verdict("remove" if sure else "caution", f"{why} (cleanyourtv: {len(off)})", cost)


def _buttons(
    facts: Facts, ranked: list[tuple[int, Known]], boards: frozenset[str], brands: frozenset[str]
) -> list[str]:
    """Los botones del mando que abren una app, según los dueños de teles como esta («4062:com.netflix.ninja»).

    Sin el inicio de serie, en muchas teles esos botones se quedan mudos. Basta una tele de la misma placa o tres de la
    marca que coincidan, y solo cuentan las apps de esta tele. Un código que el mando no envíe no estorba.
    """
    voters = [(3, tv.config) for tv in community.load().tvs if tv.id in boards]
    voters += [(1, tv.config) for tv in community.load().tvs if tv.id in brands - boards]
    voters += [(1, p.config) for tier, p in ranked if tier]
    votes: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for weight, config in voters:
        for entry in cast("list[str]", config.get("app_keys") or []):
            key, _, target = entry.rpartition(":")
            target = "settings" if target == "com.android.tv.settings" else target
            if re.fullmatch(r"(?:scan:)?\w+", key) and (target == "settings" or target in facts.apps):
                votes[key][target] += weight
    best = {key: targets.most_common(1)[0] for key, targets in votes.items()}
    return sorted(f"{key}:{target}" for key, (target, n) in best.items() if n >= 3)


def make(facts: Facts, profiles: list[Known], protected: frozenset[str]) -> Draft:
    info = facts.info
    fire = info.get("brand", "").lower() == "amazon"
    profiles = [p for p in profiles if p.fire == fire]
    home = _home_of(facts.installed)
    live = live_apps(profiles)
    on_tv = bool(live & facts.installed)
    ranked = sorted(
        ((_tier(p, info), p) for p in profiles),
        key=lambda tp: (
            -tp[0],
            _stock_home(tp[1]) != home,
            bool(tp[1].config.get("live_tv_package")) != on_tv,
            tp[1].id,
        ),
    )
    tvs = community.load().tvs
    brands = frozenset(tv.id for tv in tvs if _same_brand(f"{tv.id} {tv.name}", info))
    boards = frozenset(tv.id for tv in tvs if names_board(f"{tv.id} {tv.name}", info, tv.id in brands))
    verdicts: dict[str, Verdict] = {}
    unknown: dict[str, str] = {}
    untouchable = protected | live | facts.homes - {SETUP_WIZARD} | {*STOCK_HOMES, facts.keyboard, LAUNCHER}
    for pkg in sorted(facts.installed):
        if pkg in untouchable or _NEVER.search(pkg):
            continue
        verdict = _wizard(home, ranked) if pkg == SETUP_WIZARD else None
        named = next((Verdict("remove", why) for words, why in _BY_NAME if words.search(pkg)), None)
        verdict = verdict or _ours(pkg, ranked) or named or _theirs(pkg, facts, boards, brands)
        if verdict.where != "unknown":
            verdicts[pkg] = verdict
        elif not pkg.startswith(("com.android.", "com.google.android.")):  # los del sistema, sin más
            unknown[pkg] = verdict.why
    if not ranked:
        raise Fail(1, tr("No hay ningún perfil de este sistema del que partir"))
    top = ranked[0][0]
    case = "board" if top == 2 or boards else "brand" if top or brands else "generic"
    near = tuple(p.id for tier, p in ranked if tier and tier == top)
    based_on = (*near, *sorted(boards)) if top == 2 else (*sorted(boards), *near)
    buttons = tuple(_buttons(facts, ranked, boards, brands))
    return Draft(case, based_on, len(brands), ranked[0][1], top == 2, verdicts, buttons, unknown)


def _wizard(home: str, ranked: list[tuple[int, Known]]) -> Verdict | None:
    """El asistente de primer arranque: con el inicio de Google TV quitado reclama Home; con los demás, no estorba."""
    if any(tier and SETUP_WIZARD in p.says for tier, p in ranked):
        return None  # lo dice un perfil de la placa o de la marca
    if home == LAUNCHERX:
        return Verdict("caution", "sin el inicio de serie reclama Home y deja la pantalla vacía", "home")
    return Verdict("keep", "aquí no reclama Inicio, y puede ser el dueño del wifi guardado")


_ALL_HOMES = "cmd package query-activities --brief -a android.intent.action.MAIN -c android.intent.category.HOME"
_INPUTS = "dumpsys tv_input | grep -oE '[A-Za-z0-9_.]+/[A-Za-z0-9_.]+/HW[0-9]+' | sort -u"
# Lo que distingue un modelo de otro, de lo más a lo menos fiable. Un nombre sin cifras («Smart TV Pro») es de muchos.
_MATCH = ("ro.boot.client_type", "persist.tcl.client_type", "ro.product.model", "ro.product.name", "ro.product.device")


def read(adb: Adb, info: dict[str, str], apps: Iterable[str], profiles: Iterable[Known]) -> Facts:
    """Lee de la tele lo que hace falta para el borrador. No cambia nada."""
    ops = sorted({op for p in profiles for _, op, _ in appops(p.folder)})
    got = adb.batch(
        {
            "all": "pm list packages",
            "third": "pm list packages -3",
            "keyboard": "settings get secure default_input_method",
            "homes": _ALL_HOMES,
            "inputs": _INPUTS,
            **{f"m{i}": f"getprop {name}" for i, name in enumerate(_MATCH)},
            **{f"op{i}": f"cmd appops get com.android.systemui {op} 2>&1" for i, op in enumerate(ops)},
        }
    )

    def names(section: str) -> set[str]:
        return {line.removeprefix("package:").strip() for line in got.get(section, "").splitlines() if line.strip()}

    props = {name: got.get(f"m{i}", "").strip() for i, name in enumerate(_MATCH)}
    return Facts(
        info={key: _clean(value) for key, value in {**info, "device": props["ro.product.device"]}.items()},
        installed=frozenset(p for p in names("all") - names("third") if PKG_RE.match(p)),
        apps=frozenset(apps),
        keyboard=got.get("keyboard", "").strip().split("/", 1)[0],
        homes=frozenset(line.split("/")[0].strip() for line in got.get("homes", "").splitlines() if "/" in line),
        inputs=frozenset(line for line in names("inputs") if "/HW" in line),
        bad_ops=frozenset(
            op for i, op in enumerate(ops) if re.search(r"unknown|error|exception", got.get(f"op{i}", ""), re.I)
        ),
        props=props,
    )


def _clean(text: str) -> str:
    """Lo que la tele dice de sí misma, apto para un perfil: en una línea y sin comillas ni signos de tabla."""
    return "".join(c for c in text if c.isprintable() and c not in "'\"`|#\\").strip()[:60]


def appops(folder: Path) -> list[tuple[str, str, str]]:
    """Las líneas de appops.conf: (paquete, operación, línea entera)."""
    path = folder / "appops.conf"
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    return [(w[0], w[1], line) for line in lines if (w := line.split("#", 1)[0].split()) and len(w) == 3]


def match_of(facts: Facts) -> tuple[str, str]:
    """La propiedad y el valor con que se reconocerá este modelo."""
    for name in _MATCH:
        value = facts.props.get(name, "")
        if value and not re.search(r"['\"#\\]", value) and (re.search(r"\d", value) or "client_type" in name):
            return name, value
    name = next((n for n in reversed(_MATCH) if facts.props.get(n)), _MATCH[-1])
    return name, facts.props.get(name, "")


def profile_id(facts: Facts, taken: Iterable[str]) -> str:
    """<marca>-<modelo>-<chip>, en minúsculas; con el valor que lo distingue si ya hay otro igual."""
    info = facts.info
    model = info["model"] if re.search(r"\d", info["model"]) else info["device"] or info["name"] or info["model"]

    def slug(*parts: str) -> str:
        return re.sub(r"[^a-z0-9]+", "-", "-".join(p for p in parts if p).lower()).strip("-")

    name = slug(info["brand"], model, info["chip"])
    return name if name not in taken else slug(name, match_of(facts)[1])
