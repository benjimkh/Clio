#!/usr/bin/env bash
set -euo pipefail
PORT="${CLIO_DASHBOARD_PORT:-8799}"
pids=$(/usr/sbin/lsof -t -iTCP:"${PORT}" -sTCP:LISTEN 2>/dev/null || true)
if [[ -n "$pids" ]]; then
  kill $pids 2>/dev/null || true
  echo "Stopped dashboard on port ${PORT}"
else
  echo "No dashboard on port ${PORT}"
fi
