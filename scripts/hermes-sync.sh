#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
bash "$ROOT/scripts/hermes/sync-hermes-context.sh" "clio" "$ROOT"
bash "$ROOT/scripts/hermes/sync-hermes-skills.sh" "clio" "$ROOT"
bash "$ROOT/scripts/hermes/slim-hermes-profile.sh" "clio" 2>/dev/null || true
bash "$ROOT/scripts/pin-hermes-deepseek.sh"
echo "Hermes profile clio synced (Clio skills · deepseek default)"
