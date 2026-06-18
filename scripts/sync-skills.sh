#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

SKILLS=(clio-greeter clio-orchestrator)

for target in .cursor/skills .claude/skills; do
  mkdir -p "$ROOT/$target"
  for name in "${SKILLS[@]}"; do
    [[ -d "$ROOT/skills/$name" ]] || continue
    rm -f "$ROOT/$target/$name"
    ln -sfn "../../skills/$name" "$ROOT/$target/$name"
  done
  cp "$ROOT/skills/README.md" "$ROOT/$target/README.md" 2>/dev/null || true
done

if [[ -x "$ROOT/scripts/hermes-sync.sh" ]]; then
  bash "$ROOT/scripts/hermes-sync.sh" 2>/dev/null || echo "Note: hermes-sync skipped"
fi

echo "Synced skills (edit SKILLS array when adding skills)"
