#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec bash "$ROOT/../Forge/scripts/slim-hermes-profile.sh" "clio"
