"""Graphify CLI bridge — thin wrapper over forge_graphify_bridge."""

from __future__ import annotations

from pathlib import Path

from forge_graphify_bridge import GraphifyCliError
from forge_graphify_bridge import graphify_query as _graphify_query
from forge_graphify_bridge import graphify_update as _graphify_update
from forge_graphify_bridge import is_graph_available

from src.config import PROJECT_ROOT, corpus_path, get_settings, graphify_graph_path
from src.integrations.cache_store import append_audit, write_cache
from src.integrations.graphify_stats import persist_graph_counts_to_status


class GraphifyError(GraphifyCliError):
    """Clio alias for forge_graphify_bridge CLI errors."""


def is_available() -> bool:
    return is_graph_available(graphify_graph_path())


def graphify_update(*, corpus: Path | None = None) -> dict[str, str]:
    from src.integrations.people_index import read_people_index, write_graph_people_seeds

    write_graph_people_seeds(index=read_people_index())
    corpus = corpus or corpus_path()
    result = _graphify_update(
        corpus,
        project_root=PROJECT_ROOT,
        graph_path=graphify_graph_path(),
        on_audit=append_audit,
    )
    write_cache("graphify_status.json", result)
    persist_graph_counts_to_status()
    return result


def graphify_query(question: str, *, budget: int | None = None) -> str:
    settings = get_settings()
    return _graphify_query(
        question,
        graph_path=graphify_graph_path(),
        project_root=PROJECT_ROOT,
        budget=budget or settings.graphify_query_budget,
        on_audit=append_audit,
        missing_graph_hint="Graphify graph not built — run ./run.sh sync-docs or ./run.sh graphify-update",
    )
