"""setup.sh en un ordenador sin uv: un corte de red se reintenta y, si no pasa, se dice claro y no se sigue."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.skipif(os.name == "nt", reason="setup.sh es de macOS y Linux; en Windows, setup.ps1")

# Falla las primeras $CURL_FAILS veces, como un DNS caído; después entrega un instalador que deja un uv simulado.
CURL = """#!/bin/sh
echo x >> "$HOME/curl.log"
if [ "$(wc -l < "$HOME/curl.log")" -le "$CURL_FAILS" ]; then
  echo "curl: (6) Could not resolve host: releases.astral.sh" >&2
  exit 6
fi
cat <<'EOF'
mkdir -p "$HOME/.local/bin"
printf '#!/bin/sh\\necho "uv $*" >> "$HOME/uv.log"\\n' > "$HOME/.local/bin/uv"
chmod +x "$HOME/.local/bin/uv"
EOF
"""


def _setup(home: Path, curl_fails: int) -> subprocess.CompletedProcess[str]:
    tools = home / "bin"  # solo lo imprescindible: así no aparece el uv de verdad
    tools.mkdir()
    for name in ("sh", "dirname", "cat", "wc", "mkdir", "chmod"):
        found = shutil.which(name)
        assert found
        (tools / name).symlink_to(found)
    for name, text in (("curl", CURL), ("sleep", "#!/bin/sh\n")):
        (tools / name).write_text(text, encoding="utf-8")
        (tools / name).chmod(0o755)
    env = {"HOME": str(home), "PATH": str(tools), "CURL_FAILS": str(curl_fails)}
    cmd = [str(tools / "sh"), str(ROOT / "setup.sh"), "--for", "android"]
    return subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", timeout=30, check=False)


def test_a_short_network_cut_is_retried(tmp_path: Path) -> None:
    done = _setup(tmp_path, curl_fails=2)
    assert done.returncode == 0, done.stderr
    calls = (tmp_path / "uv.log").read_text(encoding="utf-8").splitlines()
    assert calls == ["uv sync --quiet", "uv run run.py setup --for android"]


def test_without_network_it_says_so_and_stops(tmp_path: Path) -> None:
    done = _setup(tmp_path, curl_fails=99)
    assert done.returncode == 1
    assert "Could not download uv" in done.stderr
    assert "No se pudo descargar uv" in done.stderr
    assert "not found" not in done.stderr
