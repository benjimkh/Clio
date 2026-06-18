#!/usr/bin/env bash
# Clone + scan all codebase repos (backend + frontend) and rebuild graphify.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> Backend clone"
bash scripts/clone-backend-repos.sh "$@" || true

echo "==> Frontend clone"
bash scripts/clone-frontend-repos.sh "$@" || true

echo "==> Backend scan"
bash scripts/backend-scan.sh --force --graphify "$@" || bash scripts/backend-scan.sh --force "$@"

echo "==> Frontend scan"
bash scripts/frontend-scan.sh --force --graphify "$@" || bash scripts/frontend-scan.sh --force "$@"

echo "==> Backend vault guides (Filmnet/Backend/)"
bash scripts/backend-vault-docs.sh

echo "==> Frontend vault guides (Filmnet/Frontend/)"
bash scripts/frontend-vault-docs.sh

echo "==> Graphify update"
bash scripts/graphify-update.sh

echo "==> Done — vault References/Business/ updated"
