#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ -d .venv ]]; then source .venv/bin/activate; fi
export PYTHONPATH="${PYTHONPATH:-}:$ROOT:$ROOT/../Forge/modules/greeter:$ROOT/../Forge/modules/hermes-bridge"
if [[ -f .env ]]; then set -a; source .env; set +a; fi
if [[ -n "${KNOWLEDGE_REPO_URL:-}" ]]; then
  bash scripts/sync-knowledge.sh || echo "warn: filmnet-knowledge sync skipped" >&2
fi
exec python -m src.jobs.sync_docs "$@"
