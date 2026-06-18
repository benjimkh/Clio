#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PYTHON="$ROOT/.venv/bin/python"
[[ -x "$PYTHON" ]] || PYTHON="$(command -v python3)"
VENV_BIN="$(dirname "$PYTHON")"
export PATH="$VENV_BIN:${PATH:-}"
export PYTHONPATH="${PYTHONPATH:-}:$ROOT:$ROOT/../Forge/modules/greeter:$ROOT/../Forge/modules/hermes-bridge"
exec "$PYTHON" -m src.dashboard.app
