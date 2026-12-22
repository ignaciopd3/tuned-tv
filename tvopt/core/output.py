"""La salida de una orden para un programa (o para Claude): una línea de JSON, corta y siempre con la misma forma."""

from __future__ import annotations

import json


def emit(data: object) -> None:
    print(json.dumps(data, ensure_ascii=False, separators=(",", ":")), flush=True)
