#!/usr/bin/env bash
# Push Clio souls + AGENTS.md into a Hermes profile (SOUL.md + workspace context).
set -euo pipefail

SLUG="${1:-}"
PROJECT_PATH="${2:-}"

if [[ -z "$SLUG" || -z "$PROJECT_PATH" ]]; then
  echo "Usage: $0 <slug> <project_path>" >&2
  exit 1
fi

PROJECT_PATH="$(cd "$PROJECT_PATH" && pwd)"
PROFILE_HOME="${HERMES_HOME:-$HOME/.hermes/profiles/$SLUG}"
SOUL_SRC="$PROJECT_PATH/knowledge/$SLUG/soul.md"
GREETER_SRC="$PROJECT_PATH/knowledge/greeter/soul.md"

if [[ ! -d "$PROFILE_HOME" ]]; then
  echo "Hermes profile not found: $PROFILE_HOME" >&2
  exit 1
fi

if [[ ! -f "$SOUL_SRC" ]]; then
  echo "Missing $SOUL_SRC" >&2
  exit 1
fi

SOUL_DST="$PROFILE_HOME/SOUL.md"
{
  echo "# $SLUG — Clio agent (Hermes profile)"
  echo ""
  echo "<!-- clio-hermes-sync: do not edit below without updating knowledge/$SLUG/soul.md -->"
  echo ""
  cat "$SOUL_SRC"
  echo ""
  echo "## Sub-agents (pointers only — not inlined)"
  echo ""
  if [[ -f "$GREETER_SRC" ]]; then
    echo "- Greeter: \`knowledge/greeter/soul.md\`"
  fi
  echo "- Orchestrator: \`knowledge/orchestrator/soul.md\`"
  echo "- Prompts: \`knowledge/prompts/\` · skills: \`skills/*/docs/\`"
  echo ""
  echo "## Clio runtime"
  echo ""
  echo "- Project: \`$PROJECT_PATH\`"
  echo "- Dashboard: see project README (approval-gated writes)"
  echo "- Cron tier-1 jobs: 0 LLM — Python + JSON cache only"
  echo "- Hermes handles chat, cron (tier-2), messaging gateway, memory, skill self-improvement"
} > "$SOUL_DST"

if [[ -f "$PROJECT_PATH/AGENTS.md" ]]; then
  cp "$PROJECT_PATH/AGENTS.md" "$PROFILE_HOME/workspace/AGENTS.md" 2>/dev/null || \
    cp "$PROJECT_PATH/AGENTS.md" "$PROFILE_HOME/AGENTS.md"
fi

if [[ -f "$PROJECT_PATH/.hermes.md" ]]; then
  cp "$PROJECT_PATH/.hermes.md" "$PROFILE_HOME/workspace/.hermes.md" 2>/dev/null || \
    cp "$PROJECT_PATH/.hermes.md" "$PROFILE_HOME/.hermes.md"
fi

echo "Updated $SOUL_DST"
echo "Context: AGENTS.md + .hermes.md copied when present"
