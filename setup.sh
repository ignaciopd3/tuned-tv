#!/bin/sh
# Prepara un macOS o Linux nuevo: uv (que trae Python) y lo que pida la tele. Sin sudo.
#   sh setup.sh [--for android|fire_os]
set -eu
cd "$(dirname "$0")"
if ! command -v uv >/dev/null 2>&1; then
  PATH="$HOME/.local/bin:$PATH"
  export PATH
  # Primero se descarga y después se ejecuta: en «curl | sh», un fallo de curl pasa desapercibido.
  try=1
  until command -v uv >/dev/null 2>&1; do
    if installer=$(curl -LsSf https://astral.sh/uv/install.sh) && printf '%s\n' "$installer" | sh; then break; fi
    if [ "$try" -ge 4 ]; then
      echo "Could not download uv. Check the internet connection and run this again." >&2
      echo "No se pudo descargar uv. Revisa la conexión a internet y vuelve a ejecutarlo." >&2
      exit 1
    fi
    sleep $((try * 5))
    try=$((try + 1))
  done
fi
uv sync --quiet
exec uv run run.py setup "$@"
