#!/usr/bin/env bash
# Download PersianMind v1.0 + TranslateGemma 4B GGUF into LM Studio (one-time, Iris stack).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

LMS="${LMSTUDIO_CLI:-$HOME/.lmstudio/bin/lms}"
export PATH="${HOME}/.lmstudio/bin:${PATH}"

if [[ ! -x "$LMS" ]]; then
  echo "LM Studio CLI not found at $LMS" >&2
  exit 1
fi

PERSIANMIND_URL="${IRIS_TRANSLATE_PERSIANMIND_GET:-https://huggingface.co/QuantFactory/PersianMind-v1.0-GGUF@Q4_K_M}"
TRANSLATEGEMMA_URL="${IRIS_TRANSLATE_TRANSLATEGEMMA_GET:-https://huggingface.co/mradermacher/translategemma-4b-it-GGUF@Q4_K_M}"

echo "Downloading PersianMind v1.0 (GGUF Q4_K_M)…"
"$LMS" get "$PERSIANMIND_URL" --gguf -y

echo "Downloading TranslateGemma 4B-it (GGUF Q4_K_M)…"
"$LMS" get "$TRANSLATEGEMMA_URL" --gguf -y

echo "Done. Verify with: lms ls"
echo "PersianMind license: CC BY-NC-SA (non-commercial)."
