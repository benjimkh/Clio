"""Layered query router — deterministic search before graphify + relevance guard."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.integrations.query_log import log_query_route
from src.integrations.vault_browser import vault_search

_STOP = frozenset(
    {
        "who",
        "is",
        "whos",
        "who's",
        "what",
        "where",
        "when",
        "why",
        "how",
        "does",
        "do",
        "did",
        "the",
        "a",
        "an",
        "and",
        "or",
        "in",
        "on",
        "at",
        "to",
        "for",
        "of",
        "are",
        "was",
        "were",
        "be",
        "can",
        "should",
        "would",
        "could",
        "tell",
        "me",
        "about",
        "explain",
        "describe",
        "find",
        "show",
        "say",
        "may",
        "our",
        "we",
        "my",
        "your",
        "he",
        "she",
        "they",
        "him",
        "her",
        "them",
        "it",
    }
)
_TICKET = re.compile(r"\b(FS-\d+)\b", re.I)
_DOC_TOKEN = re.compile(r"\b[A-Z][A-Z0-9_]{2,}\b")
_ABOUT = re.compile(
    r"^\s*(?:what\s+is|what'?s|where\s+is|tell\s+me\s+about|about)\s+(.+?)\s*\??\s*$",
    re.I,
)


def salient_terms(question: str) -> list[str]:
    """Terms that must appear in a relevant answer (stopwords stripped)."""
    raw = re.findall(r"[a-z0-9][a-z0-9_-]{1,}", (question or "").lower())
    out: list[str] = []
    for tok in raw:
        if tok in _STOP or len(tok) < 3:
            continue
        if tok not in out:
            out.append(tok)
    return out


def _result_from_hits(
    question: str,
    *,
    algorithm: str,
    starts: list[str],
    hits: list[dict[str, Any]],
    headline_prefix: str = "",
) -> dict[str, Any] | None:
    if not hits:
        return None

    documents: list[dict[str, Any]] = []
    for row in hits[:10]:
        vault_path = str(row.get("vault_path") or "")
        if not vault_path:
            continue
        source_file = vault_path
        if vault_path.startswith("Filmnet/"):
            source_file = "/".join(vault_path.split("/")[1:])
        snippet = str(row.get("snippet") or row.get("title") or row.get("name") or "").strip()
        label = snippet[:160] if snippet else Path(vault_path).stem
        documents.append(
            {
                "source_file": source_file,
                "vault_path": vault_path,
                "sections": [{"label": label, "location": "", "community": None}],
            }
        )

    if not documents:
        return None

    headline = headline_prefix or f"Vault search — {len(documents)} doc(s)"
    if starts:
        headline = f"{headline_prefix or 'Vault search'} — {starts[0]}"

    return {
        "answer": f"({algorithm}: {question})",
        "headline": headline,
        "summary": {
            "algorithm": algorithm,
            "depth": 0,
            "starts": starts,
            "node_count": len(documents),
        },
        "documents": documents,
        "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        "entity_query": algorithm in {"person_search", "vault_search", "ticket_search", "doc_search"},
        "query_route": algorithm,
    }


def vault_text_query_result(question: str) -> dict[str, Any] | None:
    """Full-text vault search for salient terms (tier-1)."""
    terms = salient_terms(question)
    if not terms:
        return None
    q = " ".join(terms)
    hits = vault_search(q, include_body=True, limit=20).get("results") or []
    # Require primary term in snippet or path
    primary = terms[0]
    filtered = [
        h
        for h in hits
        if primary in str(h.get("vault_path") or "").lower()
        or primary in str(h.get("snippet") or "").lower()
        or primary in str(h.get("name") or "").lower()
    ]
    return _result_from_hits(
        question,
        algorithm="vault_search",
        starts=terms,
        hits=filtered or hits[:8],
        headline_prefix=f"Matches for «{' '.join(terms)}»",
    )


def ticket_query_result(question: str) -> dict[str, Any] | None:
    m = _TICKET.search(question or "")
    if not m:
        return None
    ticket = m.group(1).upper()
    hits = vault_search(ticket, include_body=True, limit=15).get("results") or []
    return _result_from_hits(
        question,
        algorithm="ticket_search",
        starts=[ticket],
        hits=hits,
        headline_prefix=f"Jira / ticket {ticket}",
    )


def doc_token_query_result(question: str) -> dict[str, Any] | None:
    tokens = _DOC_TOKEN.findall(question or "")
    if not tokens:
        return None
    # Prefer longest token (DETEKT_GUIDE over FS)
    token = sorted(set(tokens), key=len, reverse=True)[0]
    if _TICKET.fullmatch(token):
        return None
    hits = vault_search(token, include_body=True, limit=12).get("results") or []
    filtered = [
        h
        for h in hits
        if token.lower() in str(h.get("name") or "").lower()
        or token.lower() in str(h.get("vault_path") or "").lower()
    ]
    if not filtered:
        return None
    return _result_from_hits(
        question,
        algorithm="doc_search",
        starts=[token],
        hits=filtered,
        headline_prefix=f"Doc match «{token}»",
    )


def about_query_result(question: str) -> dict[str, Any] | None:
    from src.integrations.entity_query import person_query_result

    m = _ABOUT.match((question or "").strip())
    if not m:
        return None
    subject = m.group(1).strip()
    if len(subject) < 2:
        return None
    # Concept questions ("difference between hot and cold content") — not person lookup.
    if re.search(r"\b(?:difference|between|compare|versus|vs\.?|how|why)\b", subject, re.I):
        return vault_text_query_result(subject) or vault_text_query_result(question)
    hit = person_query_result(subject)
    if hit is not None:
        return hit
    return vault_text_query_result(subject) or vault_text_query_result(f"what is {subject}")


def graphify_result_relevant(question: str, result: dict[str, Any]) -> bool:
    terms = salient_terms(question)
    if not terms:
        return True

    chunks: list[str] = []
    for doc in result.get("documents") or []:
        chunks.append(str(doc.get("source_file") or ""))
        chunks.append(str(doc.get("vault_path") or ""))
        for sec in doc.get("sections") or []:
            chunks.append(str(sec.get("label") or ""))
    summary = result.get("summary") or {}
    for start in summary.get("starts") or []:
        chunks.append(str(start))

    corpus = " ".join(chunks).lower()
    return any(term in corpus for term in terms)


def _graphify_empty(result: dict[str, Any]) -> bool:
    docs = result.get("documents") or []
    graph = result.get("graph") or {}
    return not docs and not graph.get("nodes")


def _fallback_search(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
    rejected: str | None = None,
) -> dict[str, Any] | None:
    from src.integrations.entity_query import person_query_result

    fallback = person_query_result(question, history=history) or vault_text_query_result(question)
    if fallback:
        fallback["query_fallback"] = True
        if rejected:
            fallback["graphify_rejected"] = rejected
    return fallback


def route_query(
    question: str,
    *,
    budget: int | None = None,
    history: list[dict[str, str]] | None = None,
    last_entity: str | None = None,
) -> dict[str, Any]:
    """
    Query pipeline (tier-1 first, graphify last):

    1. Person — who is NAME / bare name / tell me about
    2. Jira ticket — FS-1234
    3. Doc token — DETEKT_GUIDE, JIRA
    4. About — what is / tell me about
    5. Graphify — graph traversal
    6. Relevance guard — fallback vault search if graphify ignores terms
    """
    q = (question or "").strip()
    result = _route_query_impl(q, budget=budget, history=history, last_entity=last_entity)
    if q:
        log_query_route(q, result, history_len=len(history or []))
    return result


def _route_query_impl(
    q: str,
    *,
    budget: int | None = None,
    history: list[dict[str, str]] | None = None,
    last_entity: str | None = None,
) -> dict[str, Any]:
    if not q:
        return {
            "answer": "(empty question)",
            "headline": "Empty question",
            "summary": {},
            "documents": [],
            "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        }

    from src.integrations.query_ranker import collect_and_rank

    ranked = collect_and_rank(q, budget=budget, history=history, last_entity=last_entity)
    if ranked is not None:
        return ranked

    return {
        "answer": "(no results)",
        "headline": "No results",
        "summary": {},
        "documents": [],
        "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
    }
