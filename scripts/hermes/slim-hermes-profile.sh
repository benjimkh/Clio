#!/usr/bin/env bash
# Slim a Clio Hermes profile — remove portal skill bloat + disable heavy tools.
set -euo pipefail

SLUG="${1:-}"
if [[ -z "$SLUG" ]]; then
  echo "Usage: $0 <slug> [--gateway]" >&2
  exit 1
fi

GATEWAY=false
for arg in "$@"; do
  [[ "$arg" == "--gateway" ]] && GATEWAY=true
done

CLIO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PROFILES_YAML="$CLIO_ROOT/config/hermes-tool-profiles.yaml"
HERMES_BIN="${HERMES_BIN:-hermes}"

if ! command -v "$HERMES_BIN" >/dev/null 2>&1; then
  echo "hermes CLI not found" >&2
  exit 1
fi

PROFILE_HOME="${HERMES_HOME:-$HOME/.hermes}/profiles/$SLUG"
if [[ ! -d "$PROFILE_HOME" ]]; then
  echo "Profile missing: $PROFILE_HOME — run install-hermes-profile.sh first" >&2
  exit 1
fi

run() {
  "$HERMES_BIN" -p "$SLUG" "$@"
}

_resolve_enable_list() {
  local py="$CLIO_ROOT/.venv/bin/python"
  [[ -x "$py" ]] || py=python3
  export SLUG GATEWAY PROFILES_YAML
  "$py" - <<'PY'
import os
import sys
try:
    import yaml
except ImportError:
    sys.exit(2)

path = os.environ["PROFILES_YAML"]
slug = os.environ["SLUG"]
gateway = os.environ.get("GATEWAY") == "true"
with open(path, encoding="utf-8") as f:
    data = yaml.safe_load(f) or {}
profiles = data.get("profiles") or {}
prof = profiles.get(slug) or profiles.get("default") or {}
enable = list(prof.get("enable") or ["skills", "memory", "terminal"])
if gateway:
    for t in prof.get("gateway_extra") or []:
        if t not in enable:
            enable.append(t)
print(" ".join(enable))
PY
}

echo "Slimming Hermes profile: $SLUG"

if run skills opt-out --remove --yes 2>/dev/null; then
  echo "  Bundled skills removed or already opted out"
else
  run skills opt-out 2>/dev/null || true
  echo "  Opt-out marker set (re-run with hermes update to prune)"
fi

ENABLE_LIST=""
if [[ -f "$PROFILES_YAML" ]]; then
  export SLUG GATEWAY="$GATEWAY" PROFILES_YAML
  ENABLE_LIST="$(_resolve_enable_list 2>/dev/null || true)"
fi
if [[ -z "$ENABLE_LIST" ]]; then
  ENABLE_LIST="skills memory terminal"
  [[ "$GATEWAY" == true ]] && ENABLE_LIST="$ENABLE_LIST messaging"
fi

DISABLE_LIST=(
  web browser file code_execution vision image_gen tts todo
  session_search clarify delegation cronjob messaging computer_use
  video video_gen x_search moa context_engine homeassistant spotify yuanbao
)
if [[ -f "$PROFILES_YAML" ]]; then
  py="$CLIO_ROOT/.venv/bin/python"
  [[ -x "$py" ]] || py=python3
  extra="$("$py" - <<PY 2>/dev/null || true
import yaml
from pathlib import Path
data = yaml.safe_load(Path("$PROFILES_YAML").read_text()) or {}
print(" ".join(data.get("disabled_always") or []))
PY
)"
  if [[ -n "$extra" ]]; then
    read -ra DISABLE_ARR <<< "$extra"
    DISABLE_LIST=("${DISABLE_ARR[@]}")
  fi
fi

FILTERED_DISABLE=()
for tool in "${DISABLE_LIST[@]}"; do
  skip=false
  for en in $ENABLE_LIST; do
    [[ "$tool" == "$en" ]] && skip=true && break
  done
  $skip || FILTERED_DISABLE+=("$tool")
done

run tools disable "${FILTERED_DISABLE[@]}" 2>/dev/null || true
run tools enable $ENABLE_LIST 2>/dev/null || true

echo ""
echo "Slim profile ready: $SLUG"
echo "  Tools enabled: $ENABLE_LIST"
echo "  Clio skills only (bundled portal removed)"
echo "  Verify: $SLUG prompt-size"
