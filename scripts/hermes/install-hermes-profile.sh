#!/usr/bin/env bash
# Create or refresh a Nous Hermes Agent profile for Clio.
set -euo pipefail

CLIO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SLUG="${1:-}"
PROJECT_PATH="${2:-}"
DESCRIPTION="${3:-}"

if [[ -z "$SLUG" || -z "$PROJECT_PATH" ]]; then
  echo "Usage: $0 <slug> <project_path> [description]" >&2
  echo "Example: $0 clio . 'Vault holder'" >&2
  exit 1
fi

PROJECT_PATH="$(cd "$PROJECT_PATH" && pwd)"
HERMES_BIN="${HERMES_BIN:-hermes}"

if ! command -v "$HERMES_BIN" >/dev/null 2>&1; then
  echo "hermes CLI not found. Install:" >&2
  echo "  curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash" >&2
  exit 1
fi

if [[ -z "$DESCRIPTION" ]]; then
  DESCRIPTION="Clio — Filmnet vault holder"
fi

PROFILE_EXISTS=false
if "$HERMES_BIN" profile list 2>/dev/null | grep -qE "[[:space:]]${SLUG}[[:space:]]"; then
  PROFILE_EXISTS=true
  echo "Profile '$SLUG' already exists — refreshing Clio links"
else
  echo "Creating Hermes profile '$SLUG'…"
  "$HERMES_BIN" profile create "$SLUG" --description "$DESCRIPTION"
fi

PROFILE_HOME="$HOME/.hermes/profiles/$SLUG"

"$HERMES_BIN" -p "$SLUG" config set terminal.cwd "$PROJECT_PATH" 2>/dev/null || true
"$HERMES_BIN" -p "$SLUG" config set model.provider custom 2>/dev/null || true
"$HERMES_BIN" -p "$SLUG" config set model.base_url "http://127.0.0.1:1234/v1" 2>/dev/null || true
"$HERMES_BIN" -p "$SLUG" config set model.default "qwen2.5-9b-instruct" 2>/dev/null || true

bash "$CLIO_ROOT/scripts/hermes/sync-hermes-context.sh" "$SLUG" "$PROJECT_PATH"
bash "$CLIO_ROOT/scripts/hermes/sync-hermes-skills.sh" "$SLUG" "$PROJECT_PATH"
bash "$CLIO_ROOT/scripts/hermes/slim-hermes-profile.sh" "$SLUG" 2>/dev/null || true
bash "$CLIO_ROOT/scripts/hermes/fix-profile-alias.sh" "$SLUG" 2>/dev/null || true

echo ""
echo "Hermes profile ready: $SLUG"
echo "  Path:    $PROFILE_HOME"
echo "  Project: $PROJECT_PATH"
echo ""
echo "Next:"
echo "  $SLUG setup"
echo "  $SLUG chat"
echo "  cd $PROJECT_PATH && ./run.sh dashboard"
