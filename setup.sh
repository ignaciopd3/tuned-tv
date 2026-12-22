#!/bin/sh
# Prepara un macOS o Linux nuevo: uv (que trae Python) y lo que pida la tele. Sin sudo.
#   sh setup.sh [--for android|fire_os]
set -eu
cd "$(dirname "$0")"
if ! command -v uv >/dev/null 2>&1; then
  PATH="$HOME/.local/bin:$PATH"
  export PATH
  command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh
fi
uv sync --quiet
exec uv run run.py setup "$@"
