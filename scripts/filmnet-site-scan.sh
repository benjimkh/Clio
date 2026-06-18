#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -d .venv ]]; then source .venv/bin/activate; fi
export PYTHONPATH="${PYTHONPATH:-}:$(pwd):$(pwd)/../modules/greeter:$(pwd)/../modules/hermes-bridge"
exec python scripts/filmnet_site_scan.py "$@"
