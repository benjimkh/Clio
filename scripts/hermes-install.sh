#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FORGE="$ROOT/../Forge"
[[ -d "$FORGE" ]] || { echo "Forge not found: $FORGE" >&2; exit 1; }
bash "$FORGE/scripts/install-hermes-profile.sh" "clio" "$ROOT" "Vault holder"
bash "$FORGE/scripts/slim-hermes-profile.sh" "clio"
bash "$ROOT/scripts/pin-hermes-deepseek.sh"
