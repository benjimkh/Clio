"""Convert pipeline — auto-translate → plan → template review."""

from __future__ import annotations

from typing import Any

from src.integrations.lmstudio import LMStudioError
from src.integrations.vault_convert_planner import plan_vault_convert
from src.integrations.vault_convert_review import apply_clarifications, template_review_questions
from src.integrations.vault_convert_sparse import is_sparse_document, normalize_sparse_body
from src.integrations.vault_convert_translate import translate_if_needed


def run_convert_pipeline(
    raw: str,
    *,
    answers: dict[str, str] | None = None,
) -> dict[str, Any]:
    raw_answers = {k: str(v) for k, v in (answers or {}).items()}
    content_answers = {k: v.strip() for k, v in raw_answers.items() if v and str(v).strip()}
    text_in = (raw or "").strip()

    if len(text_in) < 12:
        return {
            "ready": False,
            "plan": None,
            "questions": [],
            "hints": ["Paste at least a few lines of markdown."],
            "translated": False,
            "working_text": text_in,
        }

    try:
        tr = translate_if_needed(text_in)
    except LMStudioError as exc:
        return {
            "ready": False,
            "plan": None,
            "questions": [],
            "hints": [f"Translation failed: {exc}"],
            "translated": False,
            "working_text": text_in,
            "error": str(exc),
        }

    working = tr["text"]
    hints: list[str] = []
    if tr.get("translation_failed"):
        hints.append(
            f"Translation rejected ({tr.get('translation_error') or 'quality check'}) — "
            "planning on your original text. Try shorter paste or edit preview manually."
        )
    elif tr.get("translated"):
        hints.append(f"Auto-translated to English ({tr.get('model') or 'Qwen'}).")

    plan_result = plan_vault_convert(working, answers=content_answers)
    hints = hints + list(plan_result.get("hints") or [])

    plan = plan_result.get("plan")
    sparse_doc = False
    if plan:
        sparse_doc = is_sparse_document(str(plan.get("body") or ""), title=str(plan.get("title") or ""))
        if sparse_doc:
            plan = dict(plan)
            if content_answers.get("template") in {"mirror", "weekly", "meeting"}:
                plan["template"] = content_answers["template"]
            plan["body"] = normalize_sparse_body(
                str(plan.get("body") or ""),
                str(plan.get("title") or ""),
                str(plan.get("template") or "mirror"),
            )
            if content_answers.get("title"):
                plan["title"] = content_answers["title"]
            plan_result = dict(plan_result)
            plan_result["plan"] = plan
            hints.append("Fill required template sections below — optional sections can stay empty.")

    planner_questions = list(plan_result.get("questions") or [])
    review_questions: list[dict[str, Any]] = []
    stored_review: list[dict[str, Any]] = []

    if plan_result.get("plan"):
        review_questions = template_review_questions(
            plan_result["plan"],
            raw_answers=raw_answers,
            translated=bool(tr.get("translated")) and not tr.get("translation_failed"),
            sparse=sparse_doc,
        )
        stored_review = review_questions
        if review_questions:
            hints.append("Required template sections need your input — leave optional fields blank.")

    if sparse_doc:
        all_questions = review_questions + planner_questions
    else:
        all_questions = planner_questions + review_questions
    ready = bool(plan_result.get("plan")) and len(all_questions) == 0

    plan = plan_result.get("plan")
    if plan and ready:
        plan = dict(plan)
        plan["body"] = normalize_sparse_body(
            str(plan.get("body") or ""),
            str(plan.get("title") or ""),
            str(plan.get("template") or "mirror"),
        )
        plan["body"] = apply_clarifications(
            str(plan.get("body") or ""),
            content_answers,
            stored_review + [{"id": q["id"], "section": q.get("section")} for q in planner_questions],
        )

    return {
        "ready": ready,
        "plan": plan,
        "questions": all_questions,
        "hints": hints,
        "confidence": plan_result.get("confidence") or {},
        "translated": bool(tr.get("translated")) and not tr.get("translation_failed"),
        "translation_failed": bool(tr.get("translation_failed")),
        "translation_error": tr.get("translation_error"),
        "translation_model": tr.get("model"),
        "working_text": working,
    }
