#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${CLIO_DASHBOARD_PORT:-8799}"
BASE="http://127.0.0.1:${PORT}"

wait_for_dashboard() {
  local i=0
  while [[ $i -lt 40 ]]; do
    if curl -sf "${BASE}/api/ping" >/dev/null 2>&1; then
      return 0
    fi
    sleep 0.25
    i=$((i + 1))
  done
  return 1
}

if /usr/sbin/lsof -nP -iTCP:"${PORT}" -sTCP:LISTEN >/dev/null 2>&1; then
  if curl -sf "${BASE}/api/health" 2>/dev/null | grep -q '"transcribe_fa"'; then
    [[ "${1:-}" == "--open" ]] && open "${BASE}"
    exit 0
  fi
  bash "$ROOT/scripts/stop_dashboard.sh" || true
  sleep 0.5
fi

mkdir -p "$ROOT/data/audit"
if [[ "${CLIO_SYNTH_AUTO_LOAD:-true}" == "true" ]]; then
  bash "$ROOT/scripts/start_lmstudio_clio.sh" >>"$ROOT/data/audit/lmstudio-clio.log" 2>&1 &
fi
nohup bash "$ROOT/scripts/run_dashboard.sh" >>"$ROOT/data/audit/dashboard.log" 2>&1 &
wait_for_dashboard || true
[[ "${1:-}" == "--open" ]] && open "${BASE}"
