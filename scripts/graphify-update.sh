#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ -d .venv ]]; then source .venv/bin/activate; fi
export PYTHONPATH="${PYTHONPATH:-}:$ROOT"
python -c "from src.integrations.graphify_bridge import graphify_update; import json; print(json.dumps(graphify_update(), indent=2))"
