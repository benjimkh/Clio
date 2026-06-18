#!/usr/bin/env bash
# Load Clio backend-analyze model (14B instruct) — unload other LLMs when switching.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FORGE="${ROOT}/../Forge"
SLOTS="${FORGE}/config/lmstudio-slots.env"
USER_SLOTS="${HOME}/.config/filmnet/lmstudio-slots.env"

LMS="${LMSTUDIO_CLI:-$HOME/.lmstudio/bin/lms}"
PORT="${LMSTUDIO_PORT:-1234}"
BASE_URL="http://127.0.0.1:${PORT}/v1"
UNLOAD_OTHERS="${CLIO_14B_UNLOAD_OTHERS:-true}"

# shellcheck disable=SC1091
source "$SLOTS"
if [[ -f "$USER_SLOTS" ]]; then
  # shellcheck disable=SC1090
  source "$USER_SLOTS"
fi

MODEL_KEY="${CLIO_14B_MODEL_KEY:-${SLOT_CODER_KEY:-qwen/qwen2.5-coder-14b}}"
MODEL_ID="${CLIO_14B_MODEL_ID:-${CLIO_BACKEND_ANALYZE_MODEL_ID:-qwen/qwen2.5-coder-14b}}"
MODEL_CTX="${CLIO_14B_CONTEXT_LENGTH:-16384}"

export PATH="${HOME}/.lmstudio/bin:${PATH}"

[[ -x "$LMS" ]] || { echo "LM Studio CLI not found at $LMS" >&2; exit 1; }

model_ready() {
  curl -sf --max-time 2 "${BASE_URL}/models" 2>/dev/null \
    | python3 -c "import sys,json; d=json.load(sys.stdin); ids=[m.get('id','') for m in d.get('data',[])]; sys.exit(0 if sys.argv[1] in ids else 1)" "$MODEL_ID" 2>/dev/null
}

ensure_server() {
  if curl -sf --max-time 2 "${BASE_URL}/models" >/dev/null 2>&1; then
    return 0
  fi
  if ! /usr/bin/pgrep -f "LM Studio" >/dev/null 2>&1; then
    /usr/bin/open -a "LM Studio" >/dev/null 2>&1 || true
  fi
  "$LMS" server start --port "$PORT" >/dev/null 2>&1 || true
  for _ in $(seq 1 30); do
    curl -sf --max-time 1 "${BASE_URL}/models" >/dev/null 2>&1 && return 0
    sleep 0.5
  done
  echo "LM Studio server not reachable on :${PORT}" >&2
  exit 1
}

ensure_server

if model_ready; then
  echo "clio-14b ready (${MODEL_ID} on :${PORT})"
  exit 0
fi

if [[ "$UNLOAD_OTHERS" == "true" ]]; then
  echo "Unloading other LLMs for Clio 14B…" >&2
  "$LMS" unload --all 2>/dev/null || true
  sleep 1
fi

echo "Loading Clio 14B ${MODEL_ID} (ctx=${MODEL_CTX})…" >&2
"$LMS" load "$MODEL_KEY" --identifier "$MODEL_ID" --context-length "$MODEL_CTX" -y \
  --dont-fetch-catalog 2>/dev/null \
  || "$LMS" load "$MODEL_KEY" --identifier "$MODEL_ID" --context-length "$MODEL_CTX" -y

for _ in $(seq 1 90); do
  if model_ready; then
    echo "clio-14b ready (${MODEL_ID} on :${PORT})"
    exit 0
  fi
  sleep 1
done

echo "Failed to load ${MODEL_ID}" >&2
exit 1
