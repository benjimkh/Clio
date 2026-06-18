#!/usr/bin/env bash
# Install faster-whisper + pre-download Persian STT model (one-time).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -d .venv ]]; then source .venv/bin/activate; fi

pip install -q 'faster-whisper>=1.1.0' 'python-multipart>=0.0.18'

MODEL="${CLIO_TRANSCRIBE_MODEL:-AmirMohseni/whisper-large-v3-persian-ct2-int8}"
DEVICE="${CLIO_TRANSCRIBE_DEVICE:-auto}"
COMPUTE="${CLIO_TRANSCRIBE_COMPUTE_TYPE:-int8_float32}"

echo "Pre-downloading STT model: $MODEL"
python - <<PY
from faster_whisper import WhisperModel

WhisperModel("$MODEL", device="$DEVICE", compute_type="$COMPUTE")
print("Model ready.")
PY

echo "Done. Try: ./run.sh transcribe-fa path/to/voice.m4a"
