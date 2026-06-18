# Clio repo paths — source from any script under scripts/.
# shellcheck shell=bash
if [[ -z "${CLIO_ROOT:-}" ]]; then
  CLIO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
fi

clio_pythonpath() {
  echo "${CLIO_ROOT}:${CLIO_ROOT}/modules/greeter:${CLIO_ROOT}/modules/hermes-bridge"
}

export_clio_pythonpath() {
  export PYTHONPATH="${PYTHONPATH:-}:$(clio_pythonpath)"
}
