#!/usr/bin/env bash
set -euo pipefail
MODULE_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FORGE_ROOT="$(cd "$MODULE_ROOT/../.." && pwd)"
exec bash "$FORGE_ROOT/scripts/install-module-profile.sh" forge-greeter "$MODULE_ROOT" \
  "Reusable greeter — scope gate, intent handoff"
