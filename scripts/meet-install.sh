#!/usr/bin/env bash
# Install Google Drive client for Meet Recordings ingest (one-time).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -d .venv ]]; then source .venv/bin/activate; fi

pip install -q \
  'google-api-python-client>=2.100' \
  'google-auth-oauthlib>=1.2' \
  'google-auth-httplib2>=0.2'

echo "Google Meet Drive client installed."
echo "Enable Calendar API + Drive API in Google Cloud Console."
echo "Next: set CLIO_GOOGLE_CLIENT_ID + CLIO_GOOGLE_CLIENT_SECRET in .env"
echo "Then: ./run.sh meet-google-auth"
