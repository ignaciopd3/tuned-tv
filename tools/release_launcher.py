"""Compila el launcher y deja en una carpeta los APK y el prebuilt.json que los fija. Lo usa launcher.yml en GitHub.

Uso: uv run python tools/release_launcher.py <carpeta> <propietario/repositorio>
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tvopt.core.i18n import tr  # noqa: E402
from tvopt.core.log import Fail, Log  # noqa: E402
from tvopt.features.apk import cert_digests  # noqa: E402
from tvopt.features.launcher.device import sha256  # noqa: E402
from tvopt.features.launcher.source import ApkCache, Source, apks  # noqa: E402


def main(out: Path, repo: str) -> int:
    src = Source.load(ROOT / "launcher")
    cyt = Path(os.environ.get("CYT_DIR") or ROOT.parent / "cleanyourtv")
    try:
        built = apks(src, cyt, "release", Log(), ApkCache(out / "cache"))
    except Fail as e:
        print(e, file=sys.stderr)
        return e.code
    certs = set[str]().union(*(cert_digests(apk) for apk in built.values()))
    if len(certs) != 1:
        print(tr("Los APK no llevan todos la misma firma"), file=sys.stderr)
        return 1
    for module, apk in built.items():
        shutil.copyfile(apk, out / f"{module}.apk")
    tag = f"launcher-{src.content_id()}"
    pinned = {
        "source": src.content_id(),
        "url": f"https://github.com/{repo}/releases/download/{tag}",
        "cert_sha256": certs.pop(),
        "apks": {module: sha256(apk) for module, apk in built.items()},
    }
    (out / "prebuilt.json").write_text(json.dumps(pinned, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(tag)
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]).resolve(), sys.argv[2]))
