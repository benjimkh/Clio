#!/usr/bin/env bash
# Open Clio Obsidian vault (local folder).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VAULT="$ROOT/vault"

if [[ ! -d "$VAULT" ]]; then
  echo "Vault missing: $VAULT" >&2
  exit 1
fi

echo "Vault: $VAULT"

if [[ -d "$ROOT/.venv" ]]; then source "$ROOT/.venv/bin/activate"; fi
export PYTHONPATH="${PYTHONPATH:-}:$ROOT:$ROOT/../Forge/modules/greeter:$ROOT/../Forge/modules/hermes-bridge"
python -c "from src.integrations.obsidian_bootstrap import bootstrap_obsidian_vault; bootstrap_obsidian_vault()" 2>/dev/null || true

if [[ "$(uname -s)" == "Darwin" ]]; then
  if [[ -d /Applications/Obsidian.app ]]; then
    encoded="$(python3 -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1], safe=''))" "$VAULT")"
    if open "obsidian://open?path=$encoded" 2>/dev/null; then
      echo "Opened in Obsidian."
      exit 0
    fi
    open -a Obsidian "$VAULT" 2>/dev/null && exit 0
  fi
  open "$VAULT"
  echo "Opened vault folder in Finder — use Obsidian: Open folder as vault."
else
  echo "Open this path in Obsidian: $VAULT"
fi
