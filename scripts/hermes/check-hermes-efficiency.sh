#!/usr/bin/env bash
# Verify Hermes profiles use slim tools + Clio-only skills.
set -euo pipefail

SLUG="${1:-clio}"
CLIO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
HERMES_BIN="${HERMES_BIN:-hermes}"
FAIL=0

check_one() {
  local slug="$1"
  echo ""
  echo "=== $slug ==="

  if ! "$HERMES_BIN" -p "$slug" tools list >/tmp/clio-tools-"$slug".txt 2>&1; then
    echo "  FAIL  profile not found"
    FAIL=1
    return
  fi

  for bad in web browser file code_execution vision image_gen delegation todo computer_use; do
    if grep -E "✓ enabled  ${bad} " /tmp/clio-tools-"$slug".txt >/dev/null 2>&1; then
      echo "  FAIL  tool enabled (burn): $bad — run ./run.sh hermes-slim"
      FAIL=1
    fi
  done

  for need in skills memory terminal; do
    if ! grep -E "✓ enabled  ${need} " /tmp/clio-tools-"$slug".txt >/dev/null 2>&1; then
      echo "  FAIL  required tool missing: $need"
      FAIL=1
    fi
  done

  if ! "$HERMES_BIN" -p "$slug" skills list >/tmp/clio-skills-"$slug".txt 2>&1; then
    echo "  FAIL  skills list failed"
    FAIL=1
    return
  fi

  if grep -E "│ [^│]+ │ [^│]* │ builtin │" /tmp/clio-skills-"$slug".txt >/dev/null 2>&1; then
    echo "  FAIL  bundled builtin skills still enabled"
    FAIL=1
  fi

  if [[ $FAIL -eq 0 ]]; then
    echo "  OK    slim tools + Clio skills"
  fi
}

check_one "$SLUG"

echo ""
if [[ $FAIL -eq 0 ]]; then
  echo "Summary: PASS"
  exit 0
fi
echo "Summary: FAIL — docs/architecture/HERMES_SKILLS_TOOLS.md"
exit 1
