#!/usr/bin/env bash
# Clio Mac app — dashboard first; sync + vault in background.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
LOG="$ROOT/data/audit/launch.log"
mkdir -p "$(dirname "$LOG")"

APP_MODE=false
for arg in "$@"; do
  [[ "$arg" == "--app" ]] && APP_MODE=true
done

notify() {
  /usr/bin/osascript -e "display notification \"$1\" with title \"Clio\"" 2>/dev/null || true
}

log() { echo "$1" >>"$LOG"; }

if [[ "$APP_MODE" == true ]]; then
  notify "Opening dashboard…"
fi

log "$(date -u +%Y-%m-%dT%H:%M:%SZ) launch_clio"

# Dashboard immediately — do not block on doc sync
bash "$ROOT/scripts/ensure_dashboard.sh" --open >>"$LOG" 2>&1 || true

notify_sync_result() {
  local overview="$ROOT/data/cache/sync_overview.json"
  if [[ ! -f "$overview" ]]; then
    notify "Doc sync incomplete — open Clio Overview"
    return
  fi
  local code=0
  "$ROOT/.venv/bin/python" - <<'PY' "$overview" || code=$?
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except OSError:
    sys.exit(4)
except json.JSONDecodeError:
    sys.exit(4)

errors = data.get("errors") or []
if errors:
    sys.exit(2)
if not data.get("last_sync"):
    sys.exit(1)
if data.get("graphify_error"):
    sys.exit(3)
sys.exit(0)
PY
  case "$code" in
    0) notify "Doc sync finished" ;;
    2) notify "Doc mirror finished with errors — see Overview" ;;
    3) notify "Doc mirror OK — graph rebuild needs attention" ;;
    *) notify "Doc sync incomplete — open Clio Overview" ;;
  esac
}

# Sync docs in background (graphify only when manifest changes)
(
  log "$(date -u +%Y-%m-%dT%H:%M:%SZ) background sync start"
  SYNC_RC=0
  if [[ -x "$ROOT/.venv/bin/python" ]]; then
    export PYTHONPATH="${PYTHONPATH:-}:$ROOT"
    SYNC_OUT="$("$ROOT/.venv/bin/python" -m src.jobs.sync_docs 2>>"$LOG")" || SYNC_RC=$?
    printf '%s\n' "$SYNC_OUT" >>"$LOG"
  else
    SYNC_OUT="$(bash "$ROOT/scripts/sync-docs.sh" 2>>"$LOG")" || SYNC_RC=$?
    printf '%s\n' "$SYNC_OUT" >>"$LOG"
  fi
  log "$(date -u +%Y-%m-%dT%H:%M:%SZ) background sync done rc=$SYNC_RC"
  if [[ "$APP_MODE" == true ]]; then
    if [[ -x "$ROOT/.venv/bin/python" ]]; then
      notify_sync_result
    elif [[ "$SYNC_RC" -eq 0 ]]; then
      notify "Doc sync finished"
    else
      notify "Doc sync incomplete — open Clio Overview"
    fi
  fi
) &

bash "$ROOT/scripts/open-vault.sh" >>"$LOG" 2>&1 || true

log "launch_clio done"
