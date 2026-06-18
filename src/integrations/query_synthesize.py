"""Retrieve-then-synthesize — bounded LLM answer from vault context."""

from __future__ import annotations

import re
from typing import Any

from src.config import get_settings
from src.integrations.entity_query import _load_body
from src.integrations.lmstudio import LMStudioError, lmstudio_is_available, run_lmstudio
from src.integrations.markdown_sections import extract_markdown_section
from src.integrations.prompt_loader import load_prompt

_FEATURE_SECTION_HEADINGS = (
    "Code-analyzed features",
    "Feature Titles",
    "Summary",
    "Confirmed gRPC capabilities",
    "Confirmed internal admin capabilities",
    "Confirmed Responsibilities From Code",
    "API Surface",
)


class QuerySynthesizeError(RuntimeError):
    pass


_SKIP_ROUTES = frozenset({"person_clarify"})


def should_synthesize(question: str, result: dict[str, Any] | None) -> bool:
    settings = get_settings()
    if not settings.clio_query_synthesize:
        return False
    if not result or not (result.get("documents") or []):
        return False
    route = str(result.get("query_route") or "")
    if route in _SKIP_ROUTES:
        return False
    from src.integrations.codebase_repo_query import is_codebase_feature_query

    if is_codebase_feature_query(question):
        return False
    from src.integrations.codebase_repo_query import is_backend_repo_question

    if is_backend_repo_question(question):
        return False
    from src.integrations.product_kb_query import is_product_kb_query

    if is_product_kb_query(question):
        return False
    if result.get("skip_synthesize") or result.get("tier1_answer"):
        return False
    if str(result.get("answer") or "").startswith("(empty"):
        return False
    return True


def resolve_synthesize_backend() -> str:
    """Pick lmstudio, hermes, or auto (lmstudio → hermes).

    When the panel pins Clio to an API provider (e.g. DeepSeek) on profile
    `clio`, use Hermes exclusively — do not fall back to local Qwen 9B/14B.
    """
    from src.integrations.clio_model_prefs import synth_backend_hint

    hint = synth_backend_hint()
    if hint == "hermes":
        from forge_hermes_bridge import hermes_profile_ready

        from src.integrations.hermes_chat import PROFILE_SLUG

        if hermes_profile_ready(PROFILE_SLUG):
            return "hermes"
        raise QuerySynthesizeError(
            "Clio profile is pinned to an API provider but Hermes profile `clio` is not ready"
        )

    backend = get_settings().clio_query_synthesize_backend.lower().strip()
    if backend == "auto":
        if lmstudio_is_available():
            return "lmstudio"
        from forge_hermes_bridge import hermes_profile_ready

        from src.integrations.hermes_chat import PROFILE_SLUG

        if hermes_profile_ready(PROFILE_SLUG):
            return "hermes"
        return "lmstudio"
    if backend in {"lmstudio", "hermes"}:
        return backend
    return "lmstudio"


def _body_excerpt(body: str, terms: list[str], *, window: int = 3, max_chars: int = 1800) -> str:
    """Pull a paragraph around the first line matching any salient term."""
    if not body or not terms:
        return body[:max_chars] if body else ""
    lines = body.splitlines()
    for idx, line in enumerate(lines):
        lower = line.lower()
        if any(t in lower for t in terms):
            start = max(0, idx - window)
            end = min(len(lines), idx + window + 1)
            return "\n".join(lines[start:end]).strip()[:max_chars]
    return body[:max_chars]


def build_retrieval_context(
    result: dict[str, Any],
    *,
    question: str = "",
    max_chars: int = 14_000,
    max_docs: int = 8,
    max_sections: int = 6,
) -> str:
    from src.integrations.profile_memory import memory_context_block
    from src.integrations.query_router import salient_terms

    terms = salient_terms(question)
    feature_question = bool(
        question
        and re.search(r"\b(?:features?|capabilities|repo|repository|codebase)\b", question, re.I)
    )
    blocks: list[str] = []
    used = 0
    memory = memory_context_block(max_chars=min(900, max_chars // 4))
    if memory:
        blocks.append(memory + "\n")
        used += len(blocks[-1])
    headline = str(result.get("headline") or "").strip()
    if headline:
        blocks.append(f"Headline: {headline}\n")
        used += len(blocks[-1])

    route = result.get("query_route")
    if route:
        blocks.append(f"Route: {route}\n")
        used += len(blocks[-1])

    docs = list(result.get("documents") or [])
    from src.integrations.query_ranker import _is_cdn_temperature_query, _promote_streaming_delivery_docs

    if _is_cdn_temperature_query(question):
        docs = _promote_streaming_delivery_docs(question, docs)

    for doc in docs[:max_docs]:
        vault_path = str(doc.get("vault_path") or "")
        if not vault_path:
            continue
        body = _load_body(vault_path)
        if feature_question and body and "codebase" in vault_path.lower():
            for heading in _FEATURE_SECTION_HEADINGS:
                section_body = extract_markdown_section(body, heading)
                if not section_body:
                    continue
                block = f"### `{vault_path}` — {heading}\n{section_body[:2200]}\n"
                if used + len(block) > max_chars:
                    return "\n".join(blocks).strip()
                blocks.append(block)
                used += len(block)
        sections = doc.get("sections") or []
        if not sections and body:
            excerpt = _body_excerpt(body, terms)
            block = f"### `{vault_path}`\n{excerpt}\n"
            if used + len(block) > max_chars:
                return "\n".join(blocks).strip()
            blocks.append(block)
            used += len(block)
            continue
        for sec in sections[:max_sections]:
            label = str(sec.get("label") or "").strip()
            loc = str(sec.get("location") or "")
            snippet = label
            if body and loc.startswith("L"):
                try:
                    line_num = int(loc[1:])
                    lines = body.splitlines()
                    start = max(0, line_num - 3)
                    end = min(len(lines), line_num + 4)
                    snippet = "\n".join(lines[start:end]).strip() or label
                except ValueError:
                    pass
            elif body:
                excerpt = _body_excerpt(body, terms)
                if excerpt and (
                    len(excerpt) > len(snippet)
                    or (terms and not any(t in snippet.lower() for t in terms))
                ):
                    snippet = excerpt
            block = f"### `{vault_path}` {loc}\n{snippet}\n"
            if used + len(block) > max_chars:
                return "\n".join(blocks).strip()
            blocks.append(block)
            used += len(block)
    return "\n".join(blocks).strip()


def build_consult_retrieval_context(
    result: dict[str, Any],
    *,
    question: str = "",
    max_chars: int = 16_000,
    max_docs: int = 8,
    max_sections: int = 6,
) -> str:
    """Prepend mandatory Filmnet.ir / VOD UX baseline before ranked vault hits."""
    from src.integrations.filmnet_product_model import filmnet_consult_knowledge_block

    baseline = filmnet_consult_knowledge_block(max_chars=min(6500, max_chars // 2))
    baseline_block = f"### Filmnet product & UX knowledge (mandatory baseline)\n{baseline}\n\n"
    remaining = max(4000, max_chars - len(baseline_block))
    ranked = build_retrieval_context(
        result,
        question=question,
        max_chars=remaining,
        max_docs=max_docs,
        max_sections=max_sections,
    )
    if ranked:
        return f"{baseline_block}### Retrieved vault context\n{ranked}"
    return baseline_block.strip()


def _format_history(history: list[dict[str, str]] | None, *, limit: int = 4) -> str:
    if not history:
        return ""
    lines: list[str] = []
    for turn in history[-limit * 2 :]:
        role = turn.get("role", "user")
        content = (turn.get("content") or "").strip()[:400]
        if content:
            lines.append(f"{role}: {content}")
    return "\n".join(lines)


def _build_user_prompt(
    question: str,
    context: str,
    *,
    history: list[dict[str, str]] | None = None,
    consult: bool = False,
) -> str:
    hist = _format_history(history, limit=6 if consult else 4)
    intro = (
        "Provide business advisory using only the retrieved vault context.\n"
        if consult
        else "Answer the question using only the retrieved vault context.\n"
    )
    parts = [intro]
    if hist:
        parts.append(f"Recent conversation:\n{hist}\n")
    parts.append(f"Question: {question.strip()}\n")
    parts.append(f"Retrieved context:\n{context}")
    return "\n".join(parts)


def _synthesize_lmstudio(prompt: str, *, consult: bool = False) -> tuple[str, dict[str, Any]]:
    settings = get_settings()
    prompt_name = "consult-synthesize-system.md" if consult else "query-synthesize-system.md"
    system = load_prompt(prompt_name)
    result = run_lmstudio(
        prompt,
        system=system,
        model=settings.lmstudio_model_9b,
        max_tokens=1200 if consult else 650,
        temperature=0.2 if consult else 0.2,
        max_prompt_chars=16_000 if consult else 12_000,
        usage_agent="consult" if consult else "synth",
        usage_route="consult_synth" if consult else "query_synth",
    )
    usage = {
        "backend": "lmstudio",
        "model": result.model,
        **result.usage,
    }
    return result.text.strip(), usage


def _synthesize_hermes(prompt: str, *, consult: bool = False) -> tuple[str, dict[str, Any]]:
    from src.integrations.cache_store import append_audit
    from src.integrations.hermes_chat import HermesChatError, run_hermes_chat

    prompt_name = "consult-synthesize-system.md" if consult else "query-synthesize-system.md"
    system = load_prompt(prompt_name)
    message = f"{system}\n\n---\n\n{prompt}"
    route = "consult_synth" if consult else "query_synth"
    agent = "consult" if consult else "synth"
    try:
        result = run_hermes_chat(
            message,
            timeout=180 if consult else 120,
            source=route,
            usage_agent=agent,
            usage_route=route,
        )
    except HermesChatError as exc:
        raise QuerySynthesizeError(str(exc)) from exc
    append_audit(
        "dashboard_chat_hermes",
        backend="hermes",
        route=route,
        agent=agent,
    )
    usage = dict(result.usage or {})
    usage.setdefault("backend", "hermes")
    usage.setdefault("model", "clio profile")
    return result.reply.strip(), usage


def synthesize_query_answer(
    question: str,
    result: dict[str, Any],
    *,
    history: list[dict[str, str]] | None = None,
    backend: str | None = None,
) -> tuple[str, dict[str, Any] | None]:
    return _synthesize_answer(question, result, history=history, backend=backend, consult=False)


def synthesize_consult_answer(
    question: str,
    result: dict[str, Any],
    *,
    history: list[dict[str, str]] | None = None,
    backend: str | None = None,
) -> tuple[str, dict[str, Any] | None]:
    return _synthesize_answer(question, result, history=history, backend=backend, consult=True)


def _synthesize_answer(
    question: str,
    result: dict[str, Any],
    *,
    history: list[dict[str, str]] | None = None,
    backend: str | None = None,
    consult: bool = False,
) -> tuple[str, dict[str, Any] | None]:
    max_chars = 16_000 if consult else 11_000
    if consult:
        context = build_consult_retrieval_context(
            result,
            question=question,
            max_chars=max_chars,
            max_docs=8,
            max_sections=6,
        )
    else:
        context = build_retrieval_context(
            result,
            question=question,
            max_chars=max_chars,
            max_docs=6,
            max_sections=5,
        )
    if not context:
        raise QuerySynthesizeError("Empty retrieval context")
    prompt = _build_user_prompt(question, context, history=history, consult=consult)
    chosen = (backend or resolve_synthesize_backend()).lower()

    errors: list[str] = []
    if chosen in {"auto", "lmstudio"}:
        try:
            answer, usage = _synthesize_lmstudio(prompt, consult=consult)
            if consult:
                from src.integrations.filmnet_product_model import ugc_drift_warning

                answer = ugc_drift_warning(question, answer)
            return answer, usage
        except LMStudioError as exc:
            errors.append(f"lmstudio: {exc}")
            if chosen == "lmstudio":
                raise QuerySynthesizeError(str(exc)) from exc

    if chosen in {"auto", "hermes"}:
        try:
            answer, usage = _synthesize_hermes(prompt, consult=consult)
            if consult:
                from src.integrations.filmnet_product_model import ugc_drift_warning

                answer = ugc_drift_warning(question, answer)
            return answer, usage
        except QuerySynthesizeError as exc:
            errors.append(f"hermes: {exc}")
            if chosen == "hermes":
                raise exc

    raise QuerySynthesizeError("; ".join(errors) or "No synthesize backend available")


def append_sources_footer(answer: str, result: dict[str, Any], *, max_docs: int = 5) -> str:
    """Compact source list after synthesis."""
    docs = result.get("documents") or []
    if not docs:
        return answer
    refs = []
    for doc in docs[:max_docs]:
        vp = doc.get("vault_path") or doc.get("source_file")
        if vp:
            refs.append(f"- `{vp}`")
    if not refs:
        return answer
    return f"{answer.rstrip()}\n\n**Sources**\n" + "\n".join(refs)
