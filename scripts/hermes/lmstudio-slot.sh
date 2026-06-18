#!/usr/bin/env bash
# Shared LM Studio slot manager — load one model profile for all HERMES agents + offline-coder.
#
# Slots: agent (7B greeter) · coder (14B) · heavy (27B) · translate (GGUF, env-driven)
#
# Usage:
#   lmstudio-slot.sh ensure agent|coder|heavy|translate
#   lmstudio-slot.sh release          # restore agent (default slot)
#   lmstudio-slot.sh status
#
set -euo pipefail

CLIO_ROOT="$(cd "$(dirname "$0")/../.." CLIO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"CLIO_ROOT="$(cd "$(dirname "$0")/.." && pwd)" pwd)"
STATE_DIR="${FILMNET_LM_STATE_DIR:-$HOME/.cache/filmnet}"
STATE_FILE="$STATE_DIR/lmstudio-slot.json"
USER_SLOTS="${HOME}/.config/filmnet/lmstudio-slots.env"

LMS="${LMSTUDIO_CLI:-$HOME/.lmstudio/bin/lms}"
PORT="${LMSTUDIO_PORT:-1234}"
BASE_URL="http://127.0.0.1:${PORT}/v1"

# shellcheck disable=SC1091
source "$CLIO_ROOT/config/lmstudio-slots.env"
if [[ -f "$USER_SLOTS" ]]; then
  # shellcheck disable=SC1090
  source "$USER_SLOTS"
fi

mkdir -p "$STATE_DIR"
export PATH="${HOME}/.lmstudio/bin:${PATH}"

LOCK_DIR="$STATE_DIR/lmstudio-slot.lockdir"

acquire_lock() {
  local start now
  start=$(/bin/date +%s)
  while ! mkdir "$LOCK_DIR" 2>/dev/null; do
    now=$(/bin/date +%s)
    if (( now - start >= 180 )); then
      return 1
    fi
    sleep 0.25
  done
  return 0
}

release_lock() {
  rmdir "$LOCK_DIR" 2>/dev/null || true
}

usage() {
  sed -n '2,12p' "$0" | tr -d '#'
  exit "${1:-0}"
}

die() {
  echo "lmstudio-slot: $*" >&2
  exit 1
}

ensure_lmstudio_app() {
  if /usr/bin/pgrep -f "LM Studio" >/dev/null 2>&1; then
    return 0
  fi
  echo "Opening LM Studio app…" >&2
  /usr/bin/open -a "LM Studio" >/dev/null 2>&1 || true
  for _ in $(seq 1 30); do
    /usr/bin/pgrep -f "LM Studio" >/dev/null 2>&1 && return 0
    sleep 0.5
  done
  die "LM Studio app did not start"
}

ensure_server() {
  if curl -sf --max-time 2 "${BASE_URL}/models" >/dev/null 2>&1; then
    return 0
  fi
  echo "Starting LM Studio server on :${PORT}…" >&2
  "$LMS" server start --port "$PORT" >/dev/null 2>&1 || true
  for _ in $(seq 1 20); do
    curl -sf --max-time 1 "${BASE_URL}/models" >/dev/null 2>&1 && return 0
    sleep 0.5
  done
  die "LM Studio server not reachable on :${PORT}"
}

model_ready() {
  local model_id="$1"
  curl -sf --max-time 2 "${BASE_URL}/models" 2>/dev/null \
    | python3 -c "import sys,json; d=json.load(sys.stdin); ids=[m.get('id','') for m in d.get('data',[])]; sys.exit(0 if sys.argv[1] in ids else 1)" "$model_id" 2>/dev/null
}

write_state() {
  local slot="$1" model_id="$2" owner="${3:-lmstudio-slot}"
  python3 - "$STATE_FILE" "$slot" "$model_id" "$owner" <<'PY'
import json, sys, time
from pathlib import Path
path, slot, model_id, owner = sys.argv[1:5]
data = {
    "slot": slot,
    "model_id": model_id,
    "owner": owner,
    "port": int(__import__("os").environ.get("LMSTUDIO_PORT", "1234")),
    "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
}
Path(path).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY
}

read_state() {
  if [[ -f "$STATE_FILE" ]]; then
    cat "$STATE_FILE"
  else
    echo '{}'
  fi
}

unload_all() {
  "$LMS" unload --all 2>/dev/null || true
  sleep 1
}

load_model() {
  local model_key="$1"
  local model_id="$2"
  local ctx="$3"
  local use_identifier="${4:-false}"

  echo "Loading slot model ${model_id} (${model_key}, ctx=${ctx})…" >&2
  if [[ "$use_identifier" == "true" ]]; then
    "$LMS" load "$model_key" --identifier "$model_id" --context-length "$ctx" -y \
      --dont-fetch-catalog 2>/dev/null \
      || "$LMS" load "$model_key" --identifier "$model_id" --context-length "$ctx" -y
  else
    "$LMS" load "$model_key" -c "$ctx" -y --dont-fetch-catalog 2>/dev/null \
      || "$LMS" load "$model_key" -c "$ctx" -y
  fi
}

wait_ready() {
  local model_id="$1"
  local attempts="${2:-90}"
  for _ in $(seq 1 "$attempts"); do
    if model_ready "$model_id"; then
      return 0
    fi
    sleep 1
  done
  return 1
}

resolve_slot() {
  local slot="$1"
  case "$slot" in
    agent)
      echo "$SLOT_AGENT_KEY|$SLOT_AGENT_ID|$SLOT_AGENT_CTX|true"
      ;;
    coder)
      echo "$SLOT_CODER_KEY|$SLOT_CODER_ID|${OFFLINE_CODER_CONTEXT:-$SLOT_CODER_CTX}|false"
      ;;
    heavy)
      echo "$SLOT_HEAVY_KEY|$SLOT_HEAVY_ID|${OFFLINE_CODER_CONTEXT:-$SLOT_HEAVY_CTX}|false"
      ;;
    translate)
      [[ -n "${LMSTUDIO_TRANSLATE_MODEL_KEY:-}" ]] || die "translate slot needs LMSTUDIO_TRANSLATE_MODEL_KEY"
      [[ -n "${LMSTUDIO_TRANSLATE_MODEL_ID:-}" ]] || die "translate slot needs LMSTUDIO_TRANSLATE_MODEL_ID"
      echo "${LMSTUDIO_TRANSLATE_MODEL_KEY}|${LMSTUDIO_TRANSLATE_MODEL_ID}|${LMSTUDIO_TRANSLATE_CONTEXT_LENGTH:-8192}|true"
      ;;
    *)
      die "unknown slot: $slot (use agent|coder|heavy|translate)"
      ;;
  esac
}

cmd_ensure() {
  local slot="${1:?slot required}"
  local owner="${LMSTUDIO_SLOT_OWNER:-$slot}"
  local key id ctx use_id
  IFS='|' read -r key id ctx use_id <<< "$(resolve_slot "$slot")"

  [[ -x "$LMS" ]] || die "LM Studio CLI not found at $LMS"

  ensure_lmstudio_app
  ensure_server

  if model_ready "$id"; then
    write_state "$slot" "$id" "$owner"
    echo "${slot} ready (${id} on :${PORT})"
    return 0
  fi

  if [[ "$slot" == "translate" && "${IRIS_TRANSLATE_UNLOAD_OTHERS:-true}" == "true" ]]; then
    echo "Unloading non-translation models…" >&2
    unload_all
  elif [[ "$slot" != "agent" ]]; then
    echo "Switching LM Studio slot → ${slot} (unloading previous model)…" >&2
    unload_all
  fi

  load_model "$key" "$id" "$ctx" "$use_id"
  wait_ready "$id" || die "failed to load ${id} (slot=${slot})"

  write_state "$slot" "$id" "$owner"
  echo "${slot} ready (${id} on :${PORT})"
}

cmd_release() {
  cmd_ensure agent
}

cmd_status() {
  echo "lmstudio-slot"
  echo "  Clio:    $CLIO_ROOT"
  echo "  Server:  $("$LMS" server status 2>&1 || echo not running)"
  echo "  State:   ${STATE_FILE}"
  echo
  read_state
  echo
  "$LMS" ps 2>/dev/null || true
}

main() {
  local cmd="${1:-status}"
  shift || true

  acquire_lock || die "could not acquire slot lock (another load in progress?)"
  trap release_lock EXIT INT TERM

  case "$cmd" in
    ensure) cmd_ensure "${1:?ensure requires slot name}" ;;
    release) cmd_release ;;
    status) cmd_status ;;
    help|-h|--help) usage 0 ;;
    *) die "unknown command: $cmd (try ensure|release|status)" ;;
  esac
}

main "$@"
