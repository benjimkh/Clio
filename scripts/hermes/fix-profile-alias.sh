#!/usr/bin/env bash
# Rewrite ~/.local/bin/<slug> wrappers to exec hermes by absolute path (minimal PATH safe).
set -euo pipefail

SLUG="${1:-}"
if [[ -z "$SLUG" ]]; then
  echo "Usage: $0 <profile-slug>" >&2
  exit 1
fi

BIN_DIR="${HOME}/.local/bin"
WRAPPER="${BIN_DIR}/${SLUG}"

resolve_hermes() {
  if [[ -n "${HERMES_BIN:-}" && -x "${HERMES_BIN}" ]]; then
    echo "${HERMES_BIN}"
    return
  fi
  if [[ -x "${BIN_DIR}/hermes" ]]; then
    echo "${BIN_DIR}/hermes"
    return
  fi
  local venv="${HOME}/.hermes/hermes-agent/venv/bin/hermes"
  if [[ -x "$venv" ]]; then
    echo "$venv"
    return
  fi
  echo "hermes CLI not found" >&2
  return 1
}

HERMES="$(resolve_hermes)"
mkdir -p "$BIN_DIR"

cat >"$WRAPPER" <<EOF
#!/bin/sh
# Forge-managed profile alias — safe when PATH omits ~/.local/bin
HERMES_BIN="\${HERMES_BIN:-${HERMES}}"
exec "\$HERMES_BIN" -p ${SLUG} "\$@"
EOF
chmod +x "$WRAPPER"
echo "Fixed profile alias: $WRAPPER → $HERMES -p $SLUG"
