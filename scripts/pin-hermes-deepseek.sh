#!/usr/bin/env bash
# Pin Hermes profile `clio` to DeepSeek (panel default) — not LM Studio custom/Qwen.
set -euo pipefail

SLUG="${1:-clio}"
PROVIDER="${CLIO_HERMES_PROVIDER:-deepseek}"
MODEL="${CLIO_HERMES_MODEL:-deepseek-chat}"
HERMES_BIN="${HERMES_BIN:-hermes}"
PROFILE_HOME="${HERMES_PROFILES_DIR:-${HERMES_HOME:-$HOME/.hermes}/profiles}/$SLUG"
CONFIG="$PROFILE_HOME/config.yaml"

if [[ ! -d "$PROFILE_HOME" ]]; then
  echo "Hermes profile not found: $PROFILE_HOME (run ./run.sh hermes-install first)" >&2
  exit 1
fi

if command -v "$HERMES_BIN" >/dev/null 2>&1; then
  "$HERMES_BIN" -p "$SLUG" config set model.provider "$PROVIDER" 2>/dev/null || true
  "$HERMES_BIN" -p "$SLUG" config set model.default "$MODEL" 2>/dev/null || true
  "$HERMES_BIN" -p "$SLUG" config unset model.base_url 2>/dev/null || true
else
  python3 - "$CONFIG" "$PROVIDER" "$MODEL" <<'PY'
import sys
from pathlib import Path

import yaml

path = Path(sys.argv[1])
provider, model = sys.argv[2], sys.argv[3]
data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else {}
if not isinstance(data, dict):
    data = {}
block = data.setdefault("model", {})
if not isinstance(block, dict):
    block = {}
    data["model"] = block
block["provider"] = provider
block["default"] = model
block.pop("base_url", None)
path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
PY
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUNTIME_PIN="$ROOT/data/runtime/model_pin.json"
mkdir -p "$(dirname "$RUNTIME_PIN")"
python3 - "$RUNTIME_PIN" "$PROVIDER" "$MODEL" <<'PY'
import json, sys
from pathlib import Path
Path(sys.argv[1]).write_text(
    json.dumps({"provider": sys.argv[2], "model": sys.argv[3]}, indent=2) + "\n",
    encoding="utf-8",
)
PY

echo "Hermes profile $SLUG → $PROVIDER / $MODEL"
