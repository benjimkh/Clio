"""Merge tier-1 keyword vault search with graphify graph traversal (0 LLM)."""

from __future__ import annotations

import os
from typing import Any


def graphify_search_enabled() -> bool:
    return os.environ.get("CLIO_VAULT_SEARCH_GRAPHIFY", "1") != "0"


def _section_snippet(sections: list[dict[str, Any]], *, max_len: int = 200) -> str:
    parts: list[str] = []
    for sec in sections[:6]:
        label = str(sec.get("label") or "").strip()
        loc = str(sec.get("location") or "").strip()
        if label and loc:
            parts.append(f"{label} ({loc})")
        elif label:
            parts.append(label)
    text = "; ".join(parts)
    return text[:max_len] if text else ""


def _ranked_docs_to_results(
    ranked: dict[str, Any],
    *,
    team: str | None = None,
    topic: str | None = None,
) -> list[dict[str, Any]]:
    from src.integrations.vault_browser import _classify_vault_path

    out: list[dict[str, Any]] = []
    for i, doc in enumerate(ranked.get("documents") or []):
        vault_path = str(doc.get("vault_path") or "").strip()
        if not vault_path:
            continue
        doc_team, doc_topic, name = _classify_vault_path(vault_path)
        if team and doc_team != team:
            continue
        if topic and doc_topic != topic:
            continue
        rank_sources = list(doc.get("rank_sources") or [])
        graph_hit = "graphify" in rank_sources
        score = 30.0 - i + (12.0 if graph_hit else 0.0)
        out.append({
            "vault_path": vault_path,
            "name": name or vault_path.rsplit("/", 1)[-1],
            "title": (name or vault_path.rsplit("/", 1)[-1]).replace("_", " "),
            "team": doc_team,
            "topic": doc_topic,
            "snippet": _section_snippet(doc.get("sections") or []),
            "score": score,
            "rank_sources": rank_sources,
            "via": "graphify" if graph_hit else "hybrid",
        })
    return out


def _merge_result_rows(
    keyword_rows: list[dict[str, Any]],
    graph_rows: list[dict[str, Any]],
    *,
    limit: int,
) -> list[dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for row in keyword_rows:
        path = str(row.get("vault_path") or "")
        if not path:
            continue
        merged[path] = {**row, "rank_sources": list(row.get("rank_sources") or ["keyword"])}
    for row in graph_rows:
        path = str(row.get("vault_path") or "")
        if not path:
            continue
        if path in merged:
            existing = merged[path]
            existing["score"] = max(float(existing.get("score") or 0), float(row.get("score") or 0))
            sources = set(existing.get("rank_sources") or [])
            sources.update(row.get("rank_sources") or [])
            existing["rank_sources"] = sorted(sources)
            if row.get("snippet") and not existing.get("snippet"):
                existing["snippet"] = row["snippet"]
            existing["via"] = "hybrid"
        else:
            merged[path] = row
    rows = sorted(merged.values(), key=lambda r: (-float(r.get("score") or 0), str(r.get("name") or "")))
    return rows[: max(1, min(limit, 200))]


def augment_with_graphify(
    keyword_payload: dict[str, Any],
    query: str,
    *,
    team: str | None = None,
    topic: str | None = None,
    limit: int = 50,
    graphify: bool | None = None,
    budget: int | None = None,
) -> dict[str, Any]:
    """Blend keyword hits with graphify-ranked documents when the graph exists."""
    q = (query or "").strip()
    if not q:
        return keyword_payload
    if graphify is False:
        return keyword_payload
    if graphify is None and not graphify_search_enabled():
        return keyword_payload
    try:
        from src.integrations.graphify_bridge import is_available as graphify_is_available
    except ImportError:
        return keyword_payload
    if not graphify_is_available():
        return keyword_payload

    from src.integrations.query_ranker import collect_and_rank

    ranked = collect_and_rank(q, budget=budget or 800)
    if not ranked or not ranked.get("documents"):
        return keyword_payload

    graph_rows = _ranked_docs_to_results(ranked, team=team, topic=topic)
    if not graph_rows:
        return keyword_payload

    keyword_rows = list(keyword_payload.get("results") or [])
    merged = _merge_result_rows(keyword_rows, graph_rows, limit=limit)
    sources = list(ranked.get("query_sources") or [])
    return {
        **keyword_payload,
        "count": len(merged),
        "results": merged,
        "search_mode": "hybrid",
        "graphify_used": "graphify" in sources,
        "query_route": ranked.get("query_route"),
    }
