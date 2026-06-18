"""Unified query chat — retrieve, synthesize, session."""

from __future__ import annotations

from typing import Any

from src.integrations.chat_session import load_session, merge_history, record_turn, save_session
from src.integrations.chat_types import FastChatResult
from src.integrations.entity_query import format_person_chat_reply, is_person_query_result
from src.integrations.graphify_query_result import format_graphify_chat_reply, graphify_query_enriched
from src.integrations.query_answer_cache import auto_cache_synth_answer, format_cached_reply, lookup_cached_answer
from src.integrations.query_synthesize import (
    QuerySynthesizeError,
    append_sources_footer,
    should_synthesize,
    synthesize_consult_answer,
    synthesize_query_answer,
)


def _insufficient_fallback(question: str, analyzed: dict[str, Any]) -> str:
    from src.integrations.query_insufficient import insufficient_fallback

    return insufficient_fallback(question, analyzed)


def _maybe_auto_analyze_repo_answer(
    question: str,
    result: dict[str, Any],
    reply: str,
    *,
    synthesized: bool,
    history: list[dict[str, str]] | None,
    budget: int | None,
    last_entity: str | None,
) -> tuple[dict[str, Any], str, bool, dict[str, Any] | None]:
    from src.integrations.backend_repo_analyze import auto_analyze_for_question
    from src.integrations.codebase_repo_query import try_codebase_feature_result
    from src.integrations.query_insufficient import answer_is_insufficient

    if not answer_is_insufficient(question, result, reply, synthesized=synthesized, history=history):
        return result, reply, synthesized, None

    analyzed = auto_analyze_for_question(question, result)
    if not analyzed.get("ok"):
        return result, _insufficient_fallback(question, analyzed), False, None

    repos = ", ".join(f"`{r}`" for r in analyzed.get("repos") or [])
    prefix = f"_Clio analyzed local clone(s) {repos} and updated the vault._\n\n"

    refreshed = try_codebase_feature_result(question)
    if refreshed and str(refreshed.get("tier1_answer") or "").strip():
        out = dict(refreshed)
        out["query_route"] = "codebase_features_analyzed"
        out["repo_analyze"] = analyzed
        return out, prefix + str(refreshed["tier1_answer"]), False, {
            "backend": "repo_analyze",
            "total_tokens": 0,
        }

    retry = graphify_query_enriched(
        question, budget=budget, history=history, last_entity=last_entity
    )
    retry = dict(retry)
    retry["repo_analyze"] = analyzed
    try:
        answer, usage = synthesize_query_answer(question, retry, history=history)
        return (
            retry,
            prefix + append_sources_footer(answer, retry),
            True,
            usage,
        )
    except QuerySynthesizeError:
        analysis_text = ""
        for row in analyzed.get("outcomes") or []:
            if row.get("analysis"):
                analysis_text = str(row["analysis"])
                break
        if analysis_text:
            return retry, prefix + analysis_text, False, {"backend": "repo_analyze", "total_tokens": 0}
        return retry, prefix + reply, synthesized, None


def handle_query_message(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
    budget: int | None = None,
    synthesize: bool | None = None,
) -> tuple[FastChatResult, str]:
    """
    Retrieve via hybrid ranker, optionally synthesize an answer, update session.

    Returns (FastChatResult, session_id).
    """
    sid, session = load_session(session_id)
    merged = merge_history(session.get("turns"), history)
    last_entity = session.get("last_entity")

    from src.integrations.codebase_repo_query import (
        is_codebase_feature_query,
        is_codebase_topic_query,
        resolve_codebase_feature_turn,
        resolve_codebase_topic_turn,
    )
    from src.integrations.query_answer_cache import purge_insufficient_cache_entries

    purge_insufficient_cache_entries()

    if is_codebase_topic_query(question, history=merged):
        topic = resolve_codebase_topic_turn(question, history=merged)
        if topic is not None:
            result, reply, usage = topic
            route = str(result.get("query_route") or "codebase_topic")
            record_turn(session, user=question, assistant=reply, query_result=result)
            save_session(sid, session)
            return (
                FastChatResult(
                    reply=reply,
                    agent="graphify",
                    route=route,
                    query_result=result,
                    session_id=sid,
                    synthesized=False,
                    usage=usage,
                ),
                sid,
            )

    if is_codebase_feature_query(question, history=merged):
        resolved = resolve_codebase_feature_turn(question, history=merged)
        if resolved is not None:
            result, reply, usage = resolved
            route = str(result.get("query_route") or "codebase_features")
            record_turn(session, user=question, assistant=reply, query_result=result)
            save_session(sid, session)
            return (
                FastChatResult(
                    reply=reply,
                    agent="graphify",
                    route=route,
                    query_result=result,
                    session_id=sid,
                    synthesized=False,
                    usage=usage,
                ),
                sid,
            )

    from src.integrations.product_kb_query import is_product_kb_query, resolve_product_kb_turn

    if is_product_kb_query(question, history=merged):
        pb = resolve_product_kb_turn(question, history=merged)
        if pb is not None:
            result, reply, usage = pb
            route = str(result.get("query_route") or "product_kb")
            record_turn(session, user=question, assistant=reply, query_result=result)
            save_session(sid, session)
            return (
                FastChatResult(
                    reply=reply,
                    agent="graphify",
                    route=route,
                    query_result=result,
                    session_id=sid,
                    synthesized=False,
                    usage=usage,
                ),
                sid,
            )

    from src.integrations.codebase_repo_query import resolve_codebase_detail_turn

    detail = resolve_codebase_detail_turn(question, history=merged)
    if detail is not None:
        result, reply, usage = detail
        route = str(result.get("query_route") or "codebase_features_expanded")
        record_turn(session, user=question, assistant=reply, query_result=result)
        save_session(sid, session)
        return (
            FastChatResult(
                reply=reply,
                agent="graphify",
                route=route,
                query_result=result,
                session_id=sid,
                synthesized=False,
                usage=usage,
            ),
            sid,
        )

    cached = None
    if not is_codebase_feature_query(question, history=merged):
        from src.integrations.codebase_repo_query import is_backend_repo_question, is_codebase_topic_query

        if (
            not is_backend_repo_question(question, history=merged)
            and not is_codebase_topic_query(question, history=merged)
            and not is_product_kb_query(question, history=merged)
        ):
            cached = lookup_cached_answer(question, history=merged)
    if cached:
        reply = format_cached_reply(cached)
        if reply:
            from src.integrations.query_insufficient import answer_is_insufficient

            sources = cached.get("sources") or []
            cache_result = {
                "headline": "Cached answer",
                "query_route": "query_cache",
                "documents": [
                    {
                        "vault_path": p,
                        "source_file": p.rsplit("/", 1)[-1],
                        "sections": [],
                    }
                    for p in sources
                ],
                "summary": {
                    "algorithm": "query_answer_cache",
                    "cache_key": cached.get("cache_key"),
                    "cache_match": cached.get("cache_match"),
                },
                "cached": True,
            }
            if not answer_is_insufficient(question, cache_result, reply, synthesized=True, history=merged):
                record_turn(session, user=question, assistant=reply, query_result=cache_result)
                save_session(sid, session)
                return (
                    FastChatResult(
                        reply=reply,
                        agent="cache",
                        route="query_cache",
                        query_result=cache_result,
                        session_id=sid,
                        synthesized=True,
                        usage={"backend": "cache", "total_tokens": 0},
                    ),
                    sid,
                )

    result = graphify_query_enriched(
        question, budget=budget, history=merged, last_entity=last_entity
    )
    tier1 = str(result.get("tier1_answer") or "").strip()
    if tier1:
        reply = tier1
        synthesized = False
        usage = None
    else:
        refs_reply = (
            format_person_chat_reply(result)
            if is_person_query_result(result)
            else format_graphify_chat_reply(result)
        )
        reply = refs_reply
        synthesized = False
        usage = None

    do_synth = (
        not tier1
        and (synthesize if synthesize is not None else should_synthesize(question, result))
    )
    if do_synth:
        try:
            answer, usage = synthesize_query_answer(question, result, history=merged)
            reply = append_sources_footer(answer, result)
            result = dict(result)
            result["synthesized"] = True
            synthesized = True
        except QuerySynthesizeError:
            pass

    result, reply, synthesized, usage = _maybe_auto_analyze_repo_answer(
        question,
        result,
        reply,
        synthesized=synthesized,
        history=merged,
        budget=budget,
        last_entity=last_entity,
    )

    if synthesized:
        auto_cache_synth_answer(question, reply, query_result=result, mode="ops")

    record_turn(session, user=question, assistant=reply, query_result=result)
    save_session(sid, session)

    tier1 = str(result.get("tier1_answer") or "").strip()
    route_name = str(result.get("query_route") or "")
    if tier1 or route_name.startswith("codebase_features") or route_name in {
        "product_kb",
        "codebase_topic",
    }:
        agent = "graphify"
        route = route_name or ("product_kb" if tier1 else "codebase_features")
    else:
        agent = "synth" if synthesized else "graphify"
        route = "query_synth" if synthesized else "graphify"
    if result.get("repo_analyze"):
        route = "repo_analyze" if route == "graphify" else route
    return (
        FastChatResult(
            reply=reply,
            agent=agent,
            route=route,
            query_result=result,
            session_id=sid,
            synthesized=synthesized,
            usage=usage,
        ),
        sid,
    )


def handle_consult_message(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
    budget: int | None = None,
) -> tuple[FastChatResult, str]:
    """Retrieve with KB bias — feature ideas bake as PM/BA PRD; else strategic advisory."""
    from src.integrations.feature_bake import FeatureBakeError, bake_feature
    from src.integrations.feature_intents import is_feature_intent, parse_feature_idea

    sid, session = load_session(session_id)
    merged = merge_history(session.get("turns"), history)

    from src.integrations.feature_clarify import (
        FeatureClarifyNeeded,
        format_clarify_reply,
        merge_clarified_idea,
        store_pending_clarify,
    )

    clarified = merge_clarified_idea(session, question)
    if clarified:
        question = clarified

    if is_feature_intent(question):
        idea, _ = parse_feature_idea(question)
        bake_idea = idea
        try:
            baked = bake_feature(
                bake_idea,
                write_vault=False,
                refresh_graphify=False,
                consult_preview=True,
                skip_clarify=bool(clarified),
            )
        except FeatureClarifyNeeded as exc:
            store_pending_clarify(
                session,
                idea=exc.original_idea or idea,
                questions=exc.questions,
            )
            reply = format_clarify_reply(
                exc.questions,
                original_idea=exc.original_idea or idea,
            )
            record_turn(session, user=question, assistant=reply, query_result=None)
            save_session(sid, session)
            return (
                FastChatResult(
                    reply=reply,
                    agent="consult",
                    route="feature_clarify",
                    session_id=sid,
                ),
                sid,
            )
        except FeatureBakeError as exc:
            reply = f"Could not plan that feature: {exc}"
            record_turn(session, user=question, assistant=reply, query_result=None)
            save_session(sid, session)
            return (
                FastChatResult(reply=reply, agent="consult", route="error", session_id=sid),
                sid,
            )
        reply = baked["reply"]
        if "create tasks for this epic" not in reply.lower():
            reply += (
                "\n\n---\n_When the PRD looks good, say **thanks** / **looks good** / "
                "**create tasks for this epic (drafts for now)** → Clio **Approvals** → Athena (Jira drafts)._"
            )
        from src.integrations.chat_session import record_feature_bake

        record_feature_bake(
            session,
            title=str(baked.get("title") or ""),
            slug=str(baked.get("slug") or ""),
            body=str(baked.get("baked_body") or reply),
            idea=bake_idea,
            vault_path=str(baked.get("vault_path") or ""),
        )
        record_turn(
            session,
            user=question,
            assistant=reply,
            query_result=baked.get("query_result"),
        )
        save_session(sid, session)
        return (
            FastChatResult(
                reply=reply,
                agent="consult",
                route="consult_feature_bake",
                query_result=baked.get("query_result"),
                session_id=sid,
                synthesized=True,
                wireframe_assets=baked.get("wireframe_assets") or [],
            ),
            sid,
        )

    last_entity = session.get("last_entity")

    cached = lookup_cached_answer(question, history=merged)
    if cached:
        reply = format_cached_reply(cached)
        if reply:
            sources = cached.get("sources") or []
            result = {
                "headline": "Cached answer",
                "query_route": "query_cache",
                "consult_mode": True,
                "documents": [
                    {
                        "vault_path": p,
                        "source_file": p.rsplit("/", 1)[-1],
                        "sections": [],
                    }
                    for p in sources
                ],
                "summary": {"algorithm": "query_answer_cache"},
                "cached": True,
            }
            record_turn(session, user=question, assistant=reply, query_result=result)
            save_session(sid, session)
            return (
                FastChatResult(
                    reply=reply,
                    agent="cache",
                    route="query_cache",
                    query_result=result,
                    session_id=sid,
                    synthesized=True,
                    usage={"backend": "cache", "total_tokens": 0},
                ),
                sid,
            )

    result = graphify_query_enriched(
        question, budget=budget, history=merged, last_entity=last_entity
    )
    result = dict(result)
    result["consult_mode"] = True

    refs_reply = (
        format_person_chat_reply(result)
        if is_person_query_result(result)
        else format_graphify_chat_reply(result)
    )
    reply = refs_reply
    synthesized = False
    usage: dict[str, Any] | None = None

    if result.get("documents"):
        try:
            answer, usage = synthesize_consult_answer(question, result, history=merged)
            reply = append_sources_footer(answer, result, max_docs=8)
            result["synthesized"] = True
            synthesized = True
        except QuerySynthesizeError:
            pass

    if synthesized:
        auto_cache_synth_answer(question, reply, query_result=result, mode="consult")

    record_turn(session, user=question, assistant=reply, query_result=result)
    save_session(sid, session)

    agent = "consult" if synthesized else "consult_refs"
    route = "consult_synth" if synthesized else "consult"
    return (
        FastChatResult(
            reply=reply,
            agent=agent,
            route=route,
            query_result=result,
            session_id=sid,
            synthesized=synthesized,
            usage=usage,
        ),
        sid,
    )
