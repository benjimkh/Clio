#!/usr/bin/env bash
# Sync greeter module skills into forge-greeter Hermes profile.
set -euo pipefail
MODULE_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FORGE_ROOT="$(cd "$MODULE_ROOT/../.." && pwd)"
PROFILE_HOME="${HERMES_HOME:-$HOME/.hermes/profiles/forge-greeter}"

if [[ ! -d "$PROFILE_HOME" ]]; then
  echo "forge-greeter profile not installed — run: $MODULE_ROOT/scripts/hermes-install.sh"
  exit 0
fi

DEST="$PROFILE_HOME/skills/forge/greeter"
mkdir -p "$DEST"
for skill_dir in "$MODULE_ROOT/skills"/*/; do
  [[ -d "$skill_dir" ]] || continue
  name="$(basename "$skill_dir")"
  [[ -f "$skill_dir/SKILL.md" ]] || continue
  rm -f "$DEST/$name"
  ln -sfn "$skill_dir" "$DEST/$name"
done

bash "$FORGE_ROOT/scripts/sync-module-context.sh" forge-greeter "$MODULE_ROOT"
echo "forge-greeter module synced"
