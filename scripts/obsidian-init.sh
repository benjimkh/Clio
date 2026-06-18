#!/usr/bin/env bash
# Seed Obsidian config for Clio vault (non-destructive). See docs/OBSIDIAN.md
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ -d .venv ]]; then source .venv/bin/activate; fi
export PYTHONPATH="${PYTHONPATH:-}:$ROOT:$ROOT/../Forge/modules/greeter:$ROOT/../Forge/modules/hermes-bridge"
python -c "
from src.integrations.obsidian_bootstrap import bootstrap_obsidian_vault
import json
print(json.dumps(bootstrap_obsidian_vault(), indent=2))
"
