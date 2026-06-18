#!/usr/bin/env bash
# Load Iris/Clio translation-only models — uses shared Forge slot manager.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SLOT="${ROOT}/../Forge/scripts/lmstudio-slot.sh"
export LMSTUDIO_SLOT_OWNER="${LMSTUDIO_SLOT_OWNER:-clio-translate}"
exec /bin/bash "$SLOT" ensure translate
