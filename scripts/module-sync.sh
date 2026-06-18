#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec bash "$ROOT/modules/greeter/scripts/module-sync.sh" 2>/dev/null || echo "greeter profile not installed"
