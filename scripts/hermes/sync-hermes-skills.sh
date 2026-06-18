#!/usr/bin/env bash
# Symlink Clio agent skills into a Hermes profile.
set -euo pipefail

CLIO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SLUG="${1:-}"
PROJECT_PATH="${2:-}"

if [[ -z "$SLUG" || -z "$PROJECT_PATH" ]]; then
  echo "Usage: $0 <slug> <project_path>" >&2
  exit 1
fi

PROJECT_PATH="$(cd "$PROJECT_PATH" && pwd)"
PROFILE_HOME="${HERMES_HOME:-$HOME/.hermes}/profiles/$SLUG"

if [[ ! -d "$PROFILE_HOME" ]]; then
  echo "Hermes profile not found: $PROFILE_HOME" >&2
  echo "Run: $CLIO_ROOT/scripts/hermes/install-hermes-profile.sh $SLUG $PROJECT_PATH" >&2
  exit 1
fi

SKILLS_SRC="$PROJECT_PATH/skills"
if [[ ! -d "$SKILLS_SRC" ]]; then
  echo "No skills/ in $PROJECT_PATH" >&2
  exit 1
fi

DEST_ROOT="$PROFILE_HOME/skills/clio/$SLUG"
mkdir -p "$DEST_ROOT"

count=0
for skill_dir in "$SKILLS_SRC"/*/; do
  [[ -d "$skill_dir" ]] || continue
  name="$(basename "$skill_dir")"
  [[ "$name" == "__AGENT_SLUG__"* ]] && continue
  [[ -f "$skill_dir/SKILL.md" ]] || continue
  target="$DEST_ROOT/$name"
  rm -f "$target"
  ln -sfn "$skill_dir" "$target"
  count=$((count + 1))
done

echo "Synced $count skills → $DEST_ROOT"
