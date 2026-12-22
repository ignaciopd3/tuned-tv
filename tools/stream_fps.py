#!/usr/bin/env python3
"""Cuenta los fotogramas que una tele Android presenta de verdad mientras Moonlight transmite un juego del PC.

Lee por ADB los momentos en que SurfaceFlinger presentó cada fotograma de la capa de vídeo de Moonlight (solo
lectura) y, si el PC tiene una gráfica NVIDIA, lo que trabajan la gráfica y su codificador. Sirve para Android TV,
Google TV y Fire TV; con un juego en marcha en la tele.

Uso: USAGE, más abajo.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # para tvopt.core.i18n al lanzarlo como script
from tvopt.core.i18n import tr  # noqa: E402
from tvopt.core.tools import find_adb  # noqa: E402

USAGE = """Uso:  python tools/stream_fps.py <segundos>
Entorno: TV_SERIAL (ip:puerto de la tele), ADB (ruta a adb).
"""
LAYER = "SurfaceView - com.limelight/com.limelight.Game"  # la capa de vídeo de Moonlight para Android
BUCKET = 10  # segundos por línea
SUNSHINE_LOG = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Sunshine" / "config" / "sunshine.log"


def gaps_ms(stamps: list[int]) -> list[float]:
    """Milisegundos entre fotogramas seguidos, de sus momentos de presentación en nanosegundos."""
    return [(b - a) / 1e6 for a, b in zip(stamps, stamps[1:])]


def classify(gaps: list[float]) -> tuple[int, int, int]:
    """A 60 por segundo: fotogramas a tiempo (~17 ms), repetidos una vez (~33 ms) y huecos mayores."""
    return sum(g < 20 for g in gaps), sum(20 <= g < 40 for g in gaps), sum(g >= 40 for g in gaps)


def sh(*cmd: str) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout
    except (subprocess.TimeoutExpired, OSError):
        return ""


def layer(adb: list[str]) -> str | None:
    for line in sh(*adb, "dumpsys SurfaceFlinger --list").splitlines():
        if line.strip().startswith(LAYER):
            return line.strip()
    return None


def presented(adb: list[str], name: str) -> list[int]:
    """Momentos (ns) en que la tele presentó cada fotograma; SurfaceFlinger guarda los últimos 127."""
    rows = [line.split() for line in sh(*adb, f"dumpsys SurfaceFlinger --latency '{name}'").splitlines()[1:]]
    return [int(r[1]) for r in rows if len(r) == 3 and r[1] not in ("0", "9223372036854775807")]


def gpu() -> tuple[int, int] | None:
    """Carga de la gráfica y de su codificador (%), si hay nvidia-smi."""
    if not shutil.which("nvidia-smi"):
        return None
    out = sh("nvidia-smi", "--query-gpu=utilization.gpu,utilization.encoder", "--format=csv,noheader,nounits")
    try:
        load, encoder = (int(x) for x in out.strip().split(","))
    except ValueError:
        return None
    return load, encoder


def main() -> None:
    serial = os.environ.get("TV_SERIAL") or sys.exit(tr("Indica la tele con la variable TV_SERIAL (ip:puerto)"))
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        sys.exit(tr(USAGE))
    seconds = int(sys.argv[1])
    adb = [find_adb() or "adb", "-s", serial, "shell"]
    name = layer(adb)
    if not name:
        sys.exit(tr("Moonlight no está transmitiendo en {serial}: abre un juego en la tele y repite", serial=serial))
    began = time.strftime("%Y-%m-%d %H:%M:%S")
    seen: set[int] = set()
    stamps: list[int] = []
    all_gaps: list[float] = []
    loads: list[tuple[int, int]] = []
    start = time.time()
    cut, next_report = 0, start + BUCKET
    print(tr("hora      fps   a tiempo  dobles  peores  max(ms)  GPU%  codif%"), flush=True)
    while time.time() - start < seconds:
        tick = time.time()
        new = sorted(t for t in (presented(adb, name) if name else []) if t not in seen)
        if not new:
            name = layer(adb)  # la transmisión pudo reiniciarse y cambiar de capa
        seen.update(new)
        stamps.extend(new)
        if tick >= next_report:
            next_report += BUCKET
            gaps = gaps_ms(stamps[max(cut - 1, 0) :])
            cut = len(stamps)
            load = gpu()
            if load:
                loads.append(load)
            g, e = load or (0, 0)
            if gaps:
                ok, double, worse = classify(gaps)
                all_gaps.extend(gaps)
                fps = len(gaps) / (sum(gaps) / 1000)
                print(
                    f"{time.strftime('%H:%M:%S')}  {fps:5.1f}  {ok:7d}  {double:6d}  {worse:6d}  {max(gaps):7.0f}"
                    f"  {g:4d}  {e:6d}",
                    flush=True,
                )
            else:
                print(time.strftime("%H:%M:%S") + "  " + tr("sin fotogramas nuevos (imagen parada o transmisión cerrada)"))
        time.sleep(max(0.0, 1.5 - (time.time() - tick)))  # 127 fotogramas son ~2,1 s a 60: así las lecturas se solapan

    if not all_gaps:
        sys.exit(tr("No se presentó ningún fotograma"))
    ok, double, worse = classify(all_gaps)
    n, total = len(all_gaps), sum(all_gaps) / 1000
    print()
    print(tr("{frames} fotogramas en {seconds:.0f} s: media de {fps:.1f} por segundo", frames=n, seconds=total, fps=n / total))
    print(
        tr(
            "a tiempo {ok:.1f} % · repetidos una vez {double:.2f} % · huecos mayores {worse:.2f} % · peor hueco {gap:.0f} ms",
            ok=100 * ok / n,
            double=100 * double / n,
            worse=100 * worse / n,
            gap=max(all_gaps),
        )
    )
    if loads:
        print(
            tr(
                "gráfica del PC: media {mean:.0f} %, máximo {top} % · codificador, máximo {encoder} %",
                mean=sum(g for g, _ in loads) / len(loads),
                top=max(g for g, _ in loads),
                encoder=max(e for _, e in loads),
            )
        )
    try:
        with open(SUNSHINE_LOG, encoding="utf-8", errors="replace") as log:
            warnings = sum(line[1:20] >= began and ("Warning" in line or "Error" in line) for line in log)
        print(tr("avisos de Sunshine en ese rato: {count}", count=warnings))
    except OSError:
        pass  # Sunshine en otro equipo, o en otra carpeta


if __name__ == "__main__":
    main()
