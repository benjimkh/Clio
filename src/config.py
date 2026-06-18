"""Clio settings."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CONFIG_DIR = PROJECT_ROOT / "config"
ANNA_ENV = PROJECT_ROOT.parent / "Anna" / ".env"
DEFAULT_VAULT = PROJECT_ROOT / "vault"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(PROJECT_ROOT / ".env", ANNA_ENV),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    clio_dashboard_port: int = 8799
    clio_vault_root: str = str(DEFAULT_VAULT)
    timezone: str = "Europe/Budapest"
    claude_bin: str = "/Users/benji/.local/bin/claude"
    claude_model: str = "sonnet"
    claude_max_budget_usd: float = 1.5
    require_approval_for_apply: bool = True
    lmstudio_base_url: str = "http://127.0.0.1:1234/v1"
    lmstudio_cli: str = str(Path.home() / ".lmstudio" / "bin" / "lms")
    lmstudio_auto_start: bool = True
    lmstudio_model_9b: str = "qwen2.5-9b-instruct"
    lmstudio_model_14b: str = "qwen2.5-14b-instruct"
    # Backend repo deep analysis — uses local coder-14b slot when instruct MLX absent
    clio_backend_analyze_model_id: str = "qwen/qwen2.5-coder-14b"
    clio_backend_analyze_auto_load: bool = True
    clio_backend_analyze_unload_others: bool = True
    clio_14b_model_key: str = "qwen/qwen2.5-coder-14b"
    clio_14b_context_length: int = 16384
    clio_synth_auto_load: bool = True
    clio_synth_unload_others: bool = True
    clio_synth_model_key: str = "qwen2.5-7b-instruct-mlx"
    clio_synth_context_length: int = 8192
    lmstudio_max_tokens: int = 4096
    lmstudio_translate_timeout: float = 120.0
    # Iris translation stack (PersianMind + TranslateGemma) — shared env with Iris
    iris_translate_enabled: bool = True
    iris_translate_unload_others: bool = True
    iris_translate_context_length: int = 8192
    iris_translate_persianmind_key: str = "QuantFactory/PersianMind-v1.0-GGUF@Q4_K_M"
    iris_translate_persianmind_id: str = "persianmind-v1.0"
    iris_translate_translategemma_key: str = "mradermacher/translategemma-4b-it-GGUF@Q4_K_M"
    iris_translate_translategemma_id: str = "translategemma-4b-it"
    # Skip translation quality gates — accept first model output (for testing)
    clio_translate_trust_model: bool = True
    # Farsi STT for Convert (faster-whisper, tier-1 — no LLM)
    clio_transcribe_model: str = "AmirMohseni/whisper-large-v3-persian-ct2-int8"
    clio_transcribe_device: str = "auto"
    clio_transcribe_compute_type: str = "int8_float32"
    clio_transcribe_quality: str = "high"
    clio_transcribe_normalize: bool = True
    clio_transcribe_hotwords: str = ""
    clio_transcribe_initial_prompt: str = ""
    clio_transcribe_normalize_extra: str = ""
    clio_transcribe_normalize_rules: str = ""
    # Google Meet — Drive ingest (read-only OAuth, tier-1 poll + STT)
    clio_google_client_id: str = ""
    clio_google_client_secret: str = ""
    clio_google_meet_folder_id: str = ""
    clio_google_calendar_id: str = "primary"
    clio_meet_calendar_days: int = 7
    clio_meet_post_meeting_buffer_min: int = 10
    clio_meet_auto_poll: bool = False
    clio_meet_poll_interval_sec: int = 300
    clio_chat_backend: str = "hermes"
    clio_query_synthesize: bool = True
    clio_query_synthesize_backend: str = "auto"
    clio_graphify_async_after_write: bool = True
    clio_gap_fill_claude: bool = True
    clio_gap_fill_budget_usd: float = 0.75
    clio_gap_fill_timeout_sec: float = 180.0
    clio_feature_bake_claude: bool = True
    clio_feature_bake_budget_usd: float = 1.25
    clio_feature_bake_claude_timeout_sec: float = 240.0
    clio_feature_clarify_claude: bool = True
    clio_feature_clarify_budget_usd: float = 0.2
    clio_competitor_analysis_claude: bool = True
    clio_competitor_analysis_budget_usd: float = 0.85
    clio_competitor_analysis_timeout_sec: float = 150.0
    clio_competitor_vault_claude: bool = True
    clio_competitor_vault_budget_usd: float = 1.0
    clio_competitor_vault_timeout_sec: float = 180.0
    clio_business_map_llm: bool = False
    clio_backend_auto_analyze: bool = True
    clio_filmnet_site_claude: bool = True
    clio_filmnet_site_budget_usd: float = 1.0
    clio_filmnet_site_timeout_sec: float = 180.0
    graphify_query_budget: int = 1500
    knowledge_repo_url: str = ""
    filmnet_knowledge_path: str = ""
    knowledge_repo_token: str = ""

    agent_glossary_min_phrase_len: int = 6
    agent_glossary_max_rows: int = 2000
    agent_memory_max_rows: int = 5000
    agent_glossary_prune_days: int = 730
    agent_memory_prune_days: int = 365


@lru_cache
def get_settings() -> Settings:
    return Settings()


def cache_path(name: str) -> Path:
    path = DATA_DIR / "cache" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def graphify_out_dir() -> Path:
    path = DATA_DIR / "graphify-out"
    path.mkdir(parents=True, exist_ok=True)
    return path


def graphify_graph_path() -> Path:
    root = vault_root_path()
    cfg = load_vault_map()
    mode = str(cfg.get("graphify_corpus") or "filmnet").lower()
    team_root = str(cfg.get("vault_team_root") or "Filmnet")
    candidates = [
        root / "graphify-out" / "graph.json",
        root / team_root / "graphify-out" / "graph.json",
        corpus_path() / "graphify-out" / "graph.json",
        graphify_out_dir() / "graph.json",
        PROJECT_ROOT / "graphify-out" / "graph.json",
    ]
    if mode != "vault":
        candidates = [
            root / team_root / "graphify-out" / "graph.json",
            root / "graphify-out" / "graph.json",
            graphify_out_dir() / "graph.json",
            PROJECT_ROOT / "graphify-out" / "graph.json",
        ]
    seen: set[str] = set()
    for path in candidates:
        key = str(path)
        if key in seen:
            continue
        seen.add(key)
        if path.is_file():
            return path
    if mode == "vault":
        return root / "graphify-out" / "graph.json"
    return root / team_root / "graphify-out" / "graph.json"


def corpus_path() -> Path:
    """Graphify corpus — full vault when graphify_corpus=vault (includes References/Filmnet-KB)."""
    cfg = load_vault_map()
    root = vault_root_path()
    mode = str(cfg.get("graphify_corpus") or "filmnet").lower()
    if mode == "vault":
        return root
    team_root = str(cfg.get("vault_team_root") or "Filmnet")
    return root / team_root


def load_vault_map() -> dict:
    path = CONFIG_DIR / "vault_map.yaml"
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def vault_root_path() -> Path:
    raw = os.environ.get("CLIO_VAULT_ROOT") or get_settings().clio_vault_root
    p = Path(raw).expanduser()
    if not p.is_absolute():
        p = (PROJECT_ROOT / p).resolve()
    return p
