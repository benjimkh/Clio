#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ -d .venv ]]; then source .venv/bin/activate; fi
export PYTHONPATH="${PYTHONPATH:-}:$ROOT:$ROOT/../Forge/modules/greeter:$ROOT/../Forge/modules/hermes-bridge"
exec python scripts/sync_filmnet_knowledge.py "$@"
