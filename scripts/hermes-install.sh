#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
bash "$ROOT/scripts/hermes/install-hermes-profile.sh" "clio" "$ROOT" "Vault holder"
bash "$ROOT/scripts/hermes/slim-hermes-profile.sh" "clio"
bash "$ROOT/scripts/pin-hermes-deepseek.sh"
