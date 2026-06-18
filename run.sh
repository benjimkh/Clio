#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [[ -d .venv ]]; then source .venv/bin/activate; fi
export PYTHONPATH="${PYTHONPATH:-}:$(pwd):$(pwd)/../Forge/modules/greeter:$(pwd)/../Forge/modules/hermes-bridge"

cmd="${1:-help}"
shift || true

case "$cmd" in
  dashboard)       bash scripts/run_dashboard.sh ;;
  dashboard-open)  bash scripts/ensure_dashboard.sh --open ;;
  dashboard-stop)  bash scripts/stop_dashboard.sh ;;
  health)          python scripts/health.py ;;
  souls)           python scripts/check_souls.py ;;
  architecture)    python scripts/check_agent_architecture.py "$@" ;;
  sync-skills)     bash scripts/sync-skills.sh ;;
  launch)          bash scripts/launch_clio.sh --app ;;
  build-mac-app)   bash scripts/build_mac_app.sh ;;
  hermes-install)  bash scripts/hermes-install.sh ;;
  hermes-slim)     bash scripts/hermes-slim.sh ;;
  hermes-efficiency) bash ../Forge/scripts/check-hermes-efficiency.sh clio ;;
  greeter-install) bash scripts/greeter-install.sh ;;
  module-sync)     bash scripts/module-sync.sh ;;
  hermes-sync)     bash scripts/hermes-sync.sh; bash scripts/module-sync.sh ;;
  hermes-chat)     clio chat "$@" ;;
  hermes-gateway)  clio gateway "$@" ;;
  open-vault)      bash scripts/open-vault.sh ;;
  obsidian-init)   bash scripts/obsidian-init.sh ;;
  obsidian-refresh-properties) python -m src.jobs.refresh_vault_properties ;;
  sync-docs)       bash scripts/sync-docs.sh "$@" ;;
  sync-knowledge)  bash scripts/sync-knowledge.sh "$@" ;;
  backend-clone)   bash scripts/clone-backend-repos.sh "$@" ;;
  backend-scan)    bash scripts/backend-scan.sh "$@" ;;
  backend-vault-docs) bash scripts/backend-vault-docs.sh "$@" ;;
  frontend-vault-docs) bash scripts/frontend-vault-docs.sh "$@" ;;
  backend-analyze) bash scripts/backend-analyze.sh "$@" ;;
  backend-vault-enrich) bash scripts/backend_vault_enrich.sh "$@" ;;
  frontend-clone)  bash scripts/clone-frontend-repos.sh "$@" ;;
  frontend-scan)   bash scripts/frontend-scan.sh "$@" ;;
  codebase-sync)   bash scripts/codebase-sync.sh "$@" ;;
  business-map)    bash scripts/business-map.sh "$@" ;;
  competitor-scan) bash scripts/competitor-scan.sh "$@" ;;
  filmnet-site-scan) bash scripts/filmnet-site-scan.sh "$@" ;;
  feature-bake)
    idea="${*:-}"
    if [[ -z "$idea" ]]; then echo "Usage: ./run.sh feature-bake \"your idea\"" >&2; exit 1; fi
    bash scripts/feature-bake.sh "$idea"
    ;;
  graphify-update) bash scripts/graphify-update.sh "$@" ;;
  translate-install) bash scripts/install_translate_models.sh ;;
  translate-load-fa)
    LMSTUDIO_TRANSLATE_MODEL_KEY="${IRIS_TRANSLATE_PERSIANMIND_KEY:-QuantFactory/PersianMind-v1.0-GGUF@Q4_K_M}" \
    LMSTUDIO_TRANSLATE_MODEL_ID="${IRIS_TRANSLATE_PERSIANMIND_ID:-persianmind-v1.0}" \
    bash scripts/start_lmstudio_translate.sh ;;
  translate-load-gemma)
    LMSTUDIO_TRANSLATE_MODEL_KEY="${IRIS_TRANSLATE_TRANSLATEGEMMA_KEY:-mradermacher/translategemma-4b-it-GGUF@Q4_K_M}" \
    LMSTUDIO_TRANSLATE_MODEL_ID="${IRIS_TRANSLATE_TRANSLATEGEMMA_ID:-translategemma-4b-it}" \
    bash scripts/start_lmstudio_translate.sh ;;
  synth-load)      bash scripts/start_lmstudio_clio.sh ;;
  14b-load)        bash scripts/start_lmstudio_14b.sh ;;
  transcribe-install) bash scripts/install_transcribe_model.sh ;;
  transcribe-fa)       python scripts/transcribe_fa.py "$@" ;;
  meet-install)        bash scripts/meet-install.sh ;;
  meet-google-auth)
    python - <<'PY'
from src.integrations.google_meet_drive import GoogleMeetError, run_oauth_flow
try:
    run_oauth_flow()
    print("Google Drive + Calendar connected for Meet.")
except GoogleMeetError as e:
    raise SystemExit(str(e))
PY
    ;;
  meet-poll)           python scripts/meet_poll.py "$@" ;;
  meet-ingest)
    path="${1:-}"
    if [[ -z "$path" ]]; then echo "Usage: ./run.sh meet-ingest <recording.mp4|file.vtt>" >&2; exit 1; fi
    python - <<PY
from pathlib import Path
from src.integrations.meet_ingest import ingest_meet_recording
import json
result = ingest_meet_recording(Path("$path").expanduser())
print(json.dumps(result, indent=2, ensure_ascii=False))
PY
    ;;
  test)            python -m unittest discover -s tests -p 'test_*.py' "$@" ;;
  test-convert)    python -m unittest tests.test_convert_heavy tests.test_vault_convert_planner tests.test_vault_convert_translate tests.test_vault_convert_pipeline tests.test_vault_write_chat -v "$@" ;;
  help|*)
    cat <<EOF
Clio — assistant

  ./run.sh open-vault        Open local Obsidian vault (vault/)
  ./run.sh obsidian-init     Seed .obsidian starter (non-destructive)
  ./run.sh obsidian-refresh-properties  Add aliases/cssclasses to existing mirrors
  ./run.sh sync-docs         Mirror repo docs → vault (tier-1, 0 LLM)
  ./run.sh sync-knowledge    Clone/pull filmnet-knowledge (optional; needs KNOWLEDGE_REPO_URL)
  ./run.sh backend-clone     Clone/pull Filmnet backend repos → Develop/backend/
  ./run.sh backend-scan      Tier-1 backend scan → vault/References/Business/Codebase/
  ./run.sh backend-analyze   Deep repo code analysis (14B) → vault Code-analyzed features
  ./run.sh backend-vault-enrich  Backfill codebase links in vault scan notes + index
  ./run.sh frontend-clone    Clone/pull frontend repos → Develop/frontend/ (or local_path overrides)
  ./run.sh frontend-scan     Tier-1 frontend scan → vault/References/Business/Frontend/
  ./run.sh codebase-sync     Backend + frontend clone, scan, graphify rebuild
  ./run.sh business-map      Generate system map + business overview docs
  ./run.sh competitor-scan   Public competitor research + gap analysis
  ./run.sh filmnet-site-scan Crawl filmnet.ir once → UX/business vault baseline for Consult
  ./run.sh feature-bake "…"  Bake raw idea → vault PRD + Jira-ready (or chat: feature: …)
  ./run.sh graphify-update   Rebuild graph from vault corpus
  ./run.sh translate-install Download PersianMind + TranslateGemma (Iris stack)
  ./run.sh translate-load-fa Load PersianMind for FA→EN convert
  ./run.sh synth-load         Load Clio synth model (unloads other LLMs)
  ./run.sh 14b-load           Load 14B for backend repo analysis (unloads other LLMs)
  ./run.sh transcribe-install Download Persian Whisper STT (faster-whisper)
  ./run.sh transcribe-fa <audio>  Transcribe Farsi voice memo to stdout
  ./run.sh meet-install      Google Drive client for Meet Recordings
  ./run.sh meet-google-auth  OAuth connect (Calendar read + Drive read)
  ./run.sh meet-poll         Poll Drive folder and ingest new recordings
  ./run.sh meet-ingest <file> Ingest local Meet recording or .vtt
  ./run.sh test              All unit tests
  ./run.sh test-convert      Heavy Convert tab tests (planner + API + write)
  ./run.sh dashboard-open    Start UI http://127.0.0.1:8799
  ./run.sh dashboard         http://127.0.0.1:8799
  ./run.sh health · ./run.sh souls · ./run.sh architecture · ./run.sh hermes-slim
  ./run.sh hermes-chat       Primary chat (Hermes)
  ./run.sh hermes-sync       Souls + skills + modules → Hermes
  ./run.sh module-sync       Greeter module profile
  ./run.sh greeter-install   forge-greeter (optional standalone)
EOF
    ;;
esac
