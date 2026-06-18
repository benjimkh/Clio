"""Clio domain DB — vault terms + memory (`data/clio.db`)."""

from __future__ import annotations

from typing import Any

from forge_agent_db import AgentStore

from src.config import DATA_DIR, get_settings

AGENT_ID = "clio"

_store: AgentStore | None = None


def get_agent_store() -> AgentStore:
    global _store
    if _store is None:
        s = get_settings()
        _store = AgentStore(
            DATA_DIR / f"{AGENT_ID}.db",
            agent_id=AGENT_ID,
            min_phrase_len=s.agent_glossary_min_phrase_len,
            max_glossary_rows=s.agent_glossary_max_rows,
            max_memory_rows=s.agent_memory_max_rows,
            glossary_prune_days=s.agent_glossary_prune_days,
            memory_prune_days=s.agent_memory_prune_days,
        )
        _store.init_db()
    return _store


def run_db_maintenance() -> dict[str, int]:
    return get_agent_store().run_maintenance()


def learn_from_approval(record: dict[str, Any]) -> None:
    get_agent_store().learn_from_approval(record, category="vault")


def memory_bootstrap() -> dict[str, Any]:
    store = get_agent_store()
    return {
        "stats": store.stats(),
        "glossary": store.list_glossary(limit=50),
        "memory": store.list_memory(limit=50),
    }
