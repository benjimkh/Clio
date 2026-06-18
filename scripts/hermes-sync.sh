#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FORGE="$ROOT/../Forge"
bash "$FORGE/scripts/sync-hermes-context.sh" "clio" "$ROOT"
bash "$FORGE/scripts/sync-hermes-skills.sh" "clio" "$ROOT"
bash "$FORGE/scripts/slim-hermes-profile.sh" "clio" 2>/dev/null || true
bash "$ROOT/scripts/pin-hermes-deepseek.sh"
echo "Hermes profile clio synced (forge skills · deepseek default)"
