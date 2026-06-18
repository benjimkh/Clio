"""Hybrid query ranker — merge tier-1 sources by term overlap (0 LLM)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

SOURCE_WEIGHT = {
    "person_index": 0.88,
    "person_search": 0.78,
    "team_index": 0.9,
    "ticket_search": 0.92,
    "doc_search": 0.82,
    "about": 0.55,
    "vault_search": 0.42,
    "graphify": 0.38,
}

_PERSON_SOURCES = frozenset({"person_index", "person_search"})

_CONSULT_KB_MARKERS = (
    "references/filmnet-kb/",
    "references/business/",
    "teams-organization",
    "product",
    "strategy",
    "business",
    "roadmap",
    "organization",
    "market",
)


_CONSULT_UX_MARKERS = (
    "product-surfaces",
    "client-applications",
    "filmnet-site",
    "filmnet-site-ux",
    "filmnet-site-business",
    "camila",
    "indra",
    "carla",
    "filmnet-kmp",
    "filmnet.ir",
    "player",
    "vod",
    "ux",
    "ui",
    "continue watching",
    "entitlement",
)


def _consult_doc_boost(corpus: str) -> float:
    text = corpus.lower()
    boost = 0.0
    if "references/filmnet-kb/" in text:
        boost = max(boost, 0.14)
    if "product-surfaces" in text or "client-applications" in text:
        boost = max(boost, 0.22)
    for marker in _CONSULT_UX_MARKERS:
        if marker in text:
            boost = max(boost, 0.12)
            break
    if "references/business/competitors" in text or "competitor-gap" in text or "competitor-recommendations" in text:
        boost = max(boost, 0.18)
    elif "references/business/" in text:
        boost = max(boost, 0.16)
    for marker in _CONSULT_KB_MARKERS[1:]:
        if marker in text:
            boost = max(boost, 0.08)
    return boost


def _result_corpus(result: dict[str, Any]) -> str:
    chunks: list[str] = []
    for doc in result.get("documents") or []:
        chunks.append(str(doc.get("vault_path") or ""))
        chunks.append(str(doc.get("source_file") or ""))
        for sec in doc.get("sections") or []:
            chunks.append(str(sec.get("label") or ""))
    summary = result.get("summary") or {}
    for start in summary.get("starts") or []:
        chunks.append(str(start))
    chunks.append(str(result.get("headline") or ""))
    return " ".join(chunks).lower()


def term_overlap(terms: list[str], corpus: str) -> float:
    if not terms:
        return 0.0
    hits = sum(1 for t in terms if t in corpus)
    return hits / len(terms)


def score_candidate(question: str, source: str, result: dict[str, Any]) -> float:
    from src.integrations.query_router import salient_terms
    from src.integrations.teams_query import is_team_query

    terms = salient_terms(question)
    corpus = _result_corpus(result)
    overlap = term_overlap(terms, corpus) if terms else 0.5
    weight = SOURCE_WEIGHT.get(source, 0.3)
    section_count = sum(len(d.get("sections") or []) for d in result.get("documents") or [])
    density = min(section_count, 8) / 8.0 * 0.05
    score = weight * 0.55 + overlap * 0.4 + density
    if is_team_query(question):
        if source == "team_index":
            score += 0.22
        elif source in _PERSON_SOURCES:
            score -= 0.12
    from src.integrations.consult_intents import is_consult_intent
    from src.integrations.feature_intents import is_feature_intent, is_feature_prefix

    if is_consult_intent(question) or is_feature_intent(question) or is_feature_prefix(question):
        score += _consult_doc_boost(corpus)
        if source == "graphify":
            score += 0.06
        elif source in {"doc_search", "vault_search", "about"}:
            score += 0.08
    if _is_cdn_temperature_query(question) and "streaming-delivery" in corpus:
        score += 0.42
    return score


def _is_cdn_temperature_query(question: str) -> bool:
    """CDN edge hot/warm/cold/archive — not product trending titles."""
    import re

    q = (question or "").lower()
    if not re.search(r"\b(hot|warm|cold|archive)\b", q):
        return False
    return bool(re.search(r"\bcontent\b|\bcdn\b|\btemperature\b|\bedge\b", q))


def _cdn_temperature_excerpt(body: str) -> str:
    terms = ["temperature", "hot", "warm", "cold", "archive", "exclusive"]
    lines = body.splitlines()
    for idx, line in enumerate(lines):
        lower = line.lower()
        if "temperature rules" in lower or (
            "hot" in lower and "warm" in lower and "cold" in lower
        ):
            start = max(0, idx - 4)
            end = min(len(lines), idx + 6)
            return "\n".join(lines[start:end]).strip()[:1400]
    for idx, line in enumerate(lines):
        lower = line.lower()
        if any(t in lower for t in terms):
            start = max(0, idx - 4)
            end = min(len(lines), idx + 6)
            return "\n".join(lines[start:end]).strip()[:1400]
    return body[:1400]


def _promote_streaming_delivery_docs(question: str, documents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not _is_cdn_temperature_query(question):
        return documents
    needle = "streaming-delivery"
    idx = next(
        (i for i, doc in enumerate(documents) if needle in str(doc.get("vault_path") or "")),
        None,
    )
    if idx is None or idx == 0:
        return documents
    promoted = documents.pop(idx)
    return [promoted] + documents


def _cdn_temperature_kb_candidate(question: str) -> dict[str, Any] | None:
    """Pin streaming-delivery KB when query is about CDN content temperature."""
    from src.integrations.entity_query import _load_body
    from src.integrations.query_router import _result_from_hits

    if not _is_cdn_temperature_query(question):
        return None
    paths = [
        "References/Filmnet-KB/knowledge/systems/streaming-delivery.md",
        "References/Filmnet-KB/knowledge/systems/services.md",
    ]
    hits: list[dict[str, Any]] = []
    for rel in paths:
        body = _load_body(rel)
        if not body:
            continue
        excerpt = _cdn_temperature_excerpt(body) if "streaming-delivery" in rel else body[:900]
        hits.append(
            {
                "vault_path": rel,
                "snippet": excerpt,
                "title": Path(rel).stem,
            }
        )
    if not hits:
        return None
    return _result_from_hits(
        question,
        algorithm="vault_search",
        starts=["content temperature"],
        hits=hits,
        headline_prefix="CDN content temperature (Filmnet-KB)",
    )


def should_run_graphify(question: str, candidates: list[tuple[str, dict[str, Any], float]]) -> bool:
    from src.integrations.entity_query import extract_person_name

    if not extract_person_name(question):
        return True
    for source, _, score in candidates:
        if source in _PERSON_SOURCES and score >= 0.72:
            return False
    return True


def _doc_section_key(doc: dict[str, Any], section: dict[str, Any]) -> str:
    return f"{doc.get('vault_path') or ''}::{section.get('label') or ''}"


def merge_candidates(
    question: str,
    candidates: list[tuple[str, dict[str, Any]]],
) -> dict[str, Any] | None:
    from src.integrations.query_router import graphify_result_relevant, salient_terms

    if not candidates:
        return None

    scored: list[tuple[str, dict[str, Any], float]] = [
        (source, result, score_candidate(question, source, result)) for source, result in candidates
    ]
    scored.sort(key=lambda row: row[2], reverse=True)
    primary_source, _, primary_score = scored[0]

    merged_docs: dict[str, dict[str, Any]] = {}
    section_best: dict[str, tuple[float, str]] = {}

    for source, result, score in scored:
        for doc in result.get("documents") or []:
            vault_path = str(doc.get("vault_path") or "")
            if not vault_path:
                continue
            if vault_path not in merged_docs:
                merged_docs[vault_path] = {
                    "source_file": doc.get("source_file") or vault_path,
                    "vault_path": vault_path,
                    "sections": [],
                    "_score": score,
                    "_sources": {source},
                }
            else:
                merged_docs[vault_path]["_score"] = max(merged_docs[vault_path]["_score"], score)
                merged_docs[vault_path]["_sources"].add(source)

            for sec in doc.get("sections") or []:
                key = _doc_section_key(doc, sec)
                prev = section_best.get(key)
                if prev is None or score > prev[0]:
                    section_best[key] = (score, source)
                    entry = merged_docs[vault_path]
                    labels = {s.get("label") for s in entry["sections"]}
                    if sec.get("label") not in labels:
                        entry["sections"].append(dict(sec))

    documents = sorted(
        merged_docs.values(),
        key=lambda d: d["_score"],
        reverse=True,
    )[:10]
    documents = _promote_streaming_delivery_docs(question, documents)
    for doc in documents:
        doc.pop("_score", None)
        sources = sorted(doc.pop("_sources", set()))
        if sources:
            doc["rank_sources"] = sources

    if not documents:
        return scored[0][1]

    graph: dict[str, Any] = {}
    graph_sources = [r for s, r, _ in scored if s == "graphify"]
    if graph_sources:
        best_graph = graph_sources[0]
        if graphify_result_relevant(question, best_graph):
            graph = best_graph.get("graph") or {}

    terms = salient_terms(question)
    headline = scored[0][1].get("headline") or f"Ranked matches — {len(documents)} doc(s)"
    if terms:
        headline = f"Best match ({primary_source}) — «{' '.join(terms)}»"

    sources_used = [s for s, _, _ in scored]
    return {
        "answer": f"(hybrid ranker: {question})",
        "headline": headline[:160],
        "summary": {
            "algorithm": "hybrid_ranker",
            "depth": 0,
            "starts": terms or scored[0][1].get("summary", {}).get("starts") or [],
            "node_count": sum(len(d.get("sections") or []) for d in documents),
            "primary_source": primary_source,
            "rank_score": round(primary_score, 3),
            "sources": sources_used,
        },
        "documents": documents,
        "graph": graph if graph.get("nodes") else {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        "entity_query": primary_source in _PERSON_SOURCES
        or primary_source in {"ticket_search", "team_index"},
        "query_route": f"hybrid_{primary_source}",
        "query_sources": sources_used,
    }


def collect_and_rank(
    question: str,
    *,
    budget: int | None = None,
    history: list[dict[str, str]] | None = None,
    last_entity: str | None = None,
) -> dict[str, Any] | None:
    """Gather all tier-1 + graphify candidates, return merged ranked result."""
    from src.integrations.entity_query import person_query_result, resolve_person_question
    from src.integrations.graphify_bridge import graphify_query
    from src.integrations.graphify_query_result import enrich_query_result
    from src.integrations.query_router import (
        _graphify_empty,
        about_query_result,
        doc_token_query_result,
        ticket_query_result,
        vault_text_query_result,
    )
    from src.integrations.teams_query import is_team_query, team_query_result

    q = (question or "").strip()
    resolved_q, clarify = resolve_person_question(q, history, last_entity=last_entity)
    if clarify:
        from src.integrations.entity_query import _clarification_result

        return _clarification_result(clarify)

    from src.integrations.codebase_repo_query import try_codebase_feature_result

    codebase = try_codebase_feature_result(q)
    if codebase is not None:
        return codebase

    candidates: list[tuple[str, dict[str, Any]]] = []

    cdn_kb = _cdn_temperature_kb_candidate(q)
    if cdn_kb is not None:
        candidates.append(("vault_search", cdn_kb))

    team = team_query_result(q)
    if team is not None:
        candidates.append(("team_index", team))

    if resolved_q and not (is_team_query(q) and team is not None):
        person = person_query_result(resolved_q, history=history)
        if person is not None:
            route = str(person.get("query_route") or "person_search")
            candidates.append((route, person))

    for source, handler in (
        ("ticket_search", ticket_query_result),
        ("doc_search", doc_token_query_result),
        ("about", about_query_result),
        ("vault_search", vault_text_query_result),
    ):
        hit = handler(q)
        if hit is not None:
            route = str(hit.get("query_route") or source)
            candidates.append((route, hit))

    scored_preview = [(s, r, score_candidate(q, s, r)) for s, r in candidates]
    if should_run_graphify(q, scored_preview):
        raw = graphify_query(q, budget=budget)
        if not raw.strip().lower().startswith("no matching nodes") and not (
            raw.startswith("(") and raw.endswith(")")
        ):
            enriched = enrich_query_result(raw)
            if not _graphify_empty(enriched):
                candidates.append(("graphify", enriched))

    return merge_candidates(q, candidates)
