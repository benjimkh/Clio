"""Template-fit review — ask user about missing required sections before vault write."""

from __future__ import annotations

import json
import re
from typing import Any

from src.config import get_settings
from src.integrations.cache_store import append_audit
from src.integrations.lmstudio import LMStudioError, run_lmstudio
from src.integrations.prompt_loader import load_prompt
from src.integrations.vault_convert_sparse import (
    is_sparse_document,
    sparse_template_questions,
)
from src.integrations.vault_templates import (
    apply_section_answers,
    load_template_body,
    merge_body_into_template,
    section_is_empty,
    template_gap_questions,
    template_section_specs,
)

_REVIEW_SYSTEM = load_prompt("vault-convert-review-system.md")


def _preview_merged(plan: dict[str, Any]) -> str:
    title = str(plan.get("title") or "Untitled")
    template = str(plan.get("template") or "mirror")
    body = str(plan.get("body") or "")
    template_body = load_template_body(template, title=title)
    return merge_body_into_template(template_body, body, title=title, template=template)


def _parse_review_json(raw: str) -> list[dict[str, Any]]:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []
    items = data.get("items") if isinstance(data, dict) else None
    if not isinstance(items, list):
        return []
    out: list[dict[str, Any]] = []
    for i, item in enumerate(items[:4]):
        if not isinstance(item, dict):
            continue
        qid = str(item.get("id") or f"clarify_llm_{i + 1}")
        if not qid.startswith("clarify_"):
            qid = f"clarify_{qid}"
        prompt = str(item.get("prompt") or "").strip()
        if not prompt:
            continue
        section = str(item.get("section") or "").strip()
        required_ids = {spec.clarify_id for spec in template_section_specs(template) if spec.required}
        out.append(
            {
                "id": qid,
                "prompt": prompt,
                "type": "text",
                "section": section,
                "suggested": str(item.get("suggested") or "").strip(),
                "kind": "llm_review",
                "required": qid in required_ids,
            }
        )
    return out


def _llm_review_questions(
    plan: dict[str, Any],
    merged: str,
    *,
    translated: bool,
    model: str | None = None,
) -> list[dict[str, Any]]:
    settings = get_settings()
    template = str(plan.get("template") or "mirror")
    title = str(plan.get("title") or "")
    body = str(plan.get("body") or "")[:6000]
    missing = [
        spec.heading
        for spec in template_section_specs(template)
        if spec.required and section_is_empty(merged, spec.heading)
    ]
    if not missing:
        return []
    prompt = (
        f"Template: {template}\nTitle: {title}\n"
        f"Translated from another language: {'yes' if translated else 'no'}\n"
        f"Required sections still empty: {', '.join(missing)}\n\n"
        f"Merged preview:\n{merged[:8000]}\n\n"
        f"Source body:\n{body}"
    )
    try:
        result = run_lmstudio(
            prompt,
            system=_REVIEW_SYSTEM,
            model=model or settings.lmstudio_model_9b,
            max_tokens=800,
            timeout=60.0,
            max_prompt_chars=10_000,
            usage_agent="convert",
            usage_route="vault_convert_review",
        )
    except LMStudioError:
        return []
    items = _parse_review_json(result.text)
    append_audit("vault_convert_review", template=template, items=len(items))
    return items


def template_review_questions(
    plan: dict[str, Any],
    *,
    raw_answers: dict[str, str] | None = None,
    translated: bool = False,
    sparse: bool | None = None,
) -> list[dict[str, Any]]:
    """Questions for required template sections still empty after merge."""
    raw_answers = raw_answers or {}
    merged = _preview_merged(plan)
    sparse_doc = sparse if sparse is not None else is_sparse_document(
        str(plan.get("body") or ""),
        title=str(plan.get("title") or ""),
    )
    seen_ids: set[str] = set()
    questions: list[dict[str, Any]] = []

    for q in sparse_template_questions(plan, merged, raw_answers, sparse=sparse_doc):
        if q["id"] not in raw_answers and q["id"] not in seen_ids:
            questions.append(q)
            seen_ids.add(q["id"])

    if translated:
        for q in _llm_review_questions(plan, merged, translated=translated):
            if q["id"] not in raw_answers and q["id"] not in seen_ids:
                questions.append(q)
                seen_ids.add(q["id"])

    return questions[:8]


def apply_clarifications(body: str, answers: dict[str, str], questions: list[dict[str, Any]]) -> str:
    """Inject user clarification answers into section headings; skip blank answers."""
    return apply_section_answers(body, answers, questions)
