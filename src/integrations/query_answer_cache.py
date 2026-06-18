"""Synth query answers — tier-1 replay (0 LLM tokens on repeat)."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.cache_store import append_audit, read_cache, utc_now, write_cache

CACHE_NAME = "query_answer_cache.json"
_MIN_OVERLAP = 0.65
_SOURCES_FOOTER = re.compile(r"\n\n\*\*Sources\*\*\n", re.I)


def strip_sources_block(answer: str) -> str:
    return _SOURCES_FOOTER.split(answer or "", maxsplit=1)[0].strip()


def _filter_cache_sources(question: str, sources: list[str]) -> list[str]:
    from src.integrations.query_ranker import _is_cdn_temperature_query

    if _is_cdn_temperature_query(question):
        pin = [s for s in sources if "streaming-delivery" in s]
        cdn = [s for s in sources if s not in pin and "cdn" in s.lower()]
        rest = [s for s in sources if s not in pin and s not in cdn]
        return (pin + cdn + rest)[:3]
    return sources[:5]


def format_cached_reply(entry: dict[str, Any]) -> str:
    body = strip_sources_block(str(entry.get("answer") or ""))
    sources = entry.get("sources") or []
    if not sources:
        return body
    refs = [f"- `{s}`" for s in sources[:5]]
    return f"{body}\n\n**Sources**\n" + "\n".join(refs)


def normalize_query_key(question: str) -> str:
    text = re.sub(r"\s+", " ", (question or "").lower().strip())
    text = re.sub(r"[^\w\s-]", "", text)
    return text[:240]


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[\w]{3,}", (text or "").lower()))


def _overlap_score(left: str, right: str) -> float:
    a = _tokenize(left)
    b = _tokenize(right)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a)


def _load_entries() -> dict[str, Any]:
    data = read_cache(CACHE_NAME)
    entries = data.get("entries")
    if not isinstance(entries, dict):
        entries = {}
    return entries


def lookup_cached_answer(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any] | None:
    """Return cached synth answer when question matches (exact or high overlap)."""
    from src.integrations.codebase_repo_query import (
        _recent_codebase_context,
        is_backend_repo_question,
        is_codebase_feature_query,
        is_codebase_topic_query,
    )

    if is_backend_repo_question(question, history=history):
        return None
    if is_codebase_topic_query(question, history=history):
        return None
    if is_codebase_feature_query(question, history=history):
        return None
    from src.integrations.product_kb_query import is_product_kb_query

    if is_product_kb_query(question, history=history):
        return None
    if history and _recent_codebase_context(history):
        return None
    if _is_repo_domain_standalone_question(question):
        return None

    key = normalize_query_key(question)
    if not key:
        return None

    entries = _load_entries()
    if key in entries:
        entry = dict(entries[key])
        entry["cache_key"] = key
        entry["cache_match"] = "exact"
        _bump_hit(key, entries)
        return entry

    best_key = ""
    best_score = 0.0
    for candidate_key in entries:
        score = _overlap_score(key, candidate_key)
        if score > best_score:
            best_score = score
            best_key = candidate_key

    if best_score < _MIN_OVERLAP or not best_key:
        return None

    entry = dict(entries[best_key])
    entry["cache_key"] = best_key
    entry["cache_match"] = "fuzzy"
    entry["cache_score"] = round(best_score, 3)
    _bump_hit(best_key, entries)
    return entry


def delete_cached_answer(question: str) -> bool:
    key = normalize_query_key(question)
    if not key:
        return False
    entries = _load_entries()
    if key not in entries:
        return False
    del entries[key]
    write_cache(CACHE_NAME, {"entries": entries})
    return True


_CACHE_INSUFFICIENT = re.compile(
    r"does not specify|more information would be needed|context provided does not|"
    r"no specific count|cannot be resolved from context",
    re.I,
)


def _is_repo_domain_standalone_question(question: str) -> bool:
    """Repo-shaped Ops questions must never replay stale synth cache."""
    from src.integrations.codebase_repo_query import _COUNT_OR_TYPE, _REPO_DOMAIN

    q = question or ""
    if _COUNT_OR_TYPE.search(q) and _REPO_DOMAIN.search(q):
        return True
    if _REPO_DOMAIN.search(q) and len(q.strip()) < 120:
        return True
    return False


def purge_insufficient_cache_entries() -> int:
    """Remove cached synth answers that fail repo-quality checks."""
    from src.integrations.codebase_repo_query import is_backend_repo_question

    from src.integrations.query_insufficient import answer_is_insufficient

    entries = _load_entries()
    removed = 0
    for key, entry in list(entries.items()):
        question = str(entry.get("question") or key)
        if is_backend_repo_question(question):
            del entries[key]
            removed += 1
            continue
        if _is_repo_domain_standalone_question(question):
            del entries[key]
            removed += 1
            continue
        reply = format_cached_reply(entry)
        if _CACHE_INSUFFICIENT.search(reply):
            del entries[key]
            removed += 1
            continue
        if answer_is_insufficient(
            question,
            {"documents": [{"vault_path": s} for s in entry.get("sources") or []]},
            reply,
            synthesized=True,
        ):
            del entries[key]
            removed += 1
    if removed:
        write_cache(CACHE_NAME, {"entries": entries})
    return removed


def auto_cache_synth_answer(
    question: str,
    answer: str,
    *,
    query_result: dict[str, Any] | None = None,
    mode: str = "ops",
) -> None:
    """Persist synth output for 0-token replay — failures must not break chat."""
    try:
        from src.integrations.query_insufficient import answer_is_insufficient

        if answer_is_insufficient(
            question,
            query_result,
            answer,
            synthesized=True,
        ):
            return
        store_cached_answer(question, answer, query_result=query_result, mode=mode)
    except (ValueError, OSError):
        pass


def store_cached_answer(
    question: str,
    answer: str,
    *,
    query_result: dict[str, Any] | None = None,
    mode: str = "ops",
) -> dict[str, Any]:
    key = normalize_query_key(question)
    if not key or not (answer or "").strip():
        raise ValueError("question and answer required")

    entries = _load_entries()
    docs: list[str] = []
    if query_result:
        for doc in query_result.get("documents") or []:
            vp = doc.get("vault_path") or doc.get("source_file")
            if vp:
                docs.append(str(vp))
    docs = _filter_cache_sources(question, docs)

    payload = {
        "question": question.strip()[:2000],
        "answer": strip_sources_block(answer.strip())[:12000],
        "mode": mode,
        "sources": docs,
        "query_route": str((query_result or {}).get("query_route") or ""),
        "cached_at": utc_now(),
        "hit_count": int((entries.get(key) or {}).get("hit_count") or 0),
    }
    entries[key] = payload
    write_cache(CACHE_NAME, {"entries": entries})
    append_audit(
        "query_answer_cached",
        cache_key=key,
        mode=mode,
        sources=len(docs),
    )
    return payload


def _bump_hit(key: str, entries: dict[str, Any]) -> None:
    row = entries.get(key)
    if not row:
        return
    row["hit_count"] = int(row.get("hit_count") or 0) + 1
    row["last_hit_at"] = utc_now()
    write_cache(CACHE_NAME, {"entries": entries})
    append_audit("query_answer_cache_hit", cache_key=key, hit_count=row["hit_count"])
