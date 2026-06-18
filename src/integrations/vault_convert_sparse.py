"""Sparse paste detection — ask for missing required template sections only."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.vault_templates import (
    load_template_body,
    merge_body_into_template,
    template_gap_questions,
)

_WORD = re.compile(r"\S+")
_H2 = re.compile(r"^##\s", re.MULTILINE)
_H1 = re.compile(r"^#\s+(.+)$", re.MULTILINE)

_SPARSE_MAX_WORDS = 45
_SPARSE_MAX_WORDS_NO_SECTIONS = 100


def word_count(text: str) -> int:
    return len(_WORD.findall(text or ""))


def is_sparse_document(body: str, *, title: str = "") -> bool:
    """True when paste is too thin for a well-formed template note."""
    text = (body or "").strip()
    if not text:
        return True
    words = word_count(text)
    if words <= _SPARSE_MAX_WORDS:
        return True
    if not _H2.search(text) and words <= _SPARSE_MAX_WORDS_NO_SECTIONS:
        return True
    generic = {t.lower() for t in (title, "untitled note", "document", "draft") if t}
    if words <= 60 and _extract_h1(text).lower() in generic:
        return True
    return False


def _extract_h1(text: str) -> str:
    m = _H1.search(text)
    return m.group(1).strip() if m else ""


def normalize_sparse_body(body: str, title: str, template: str) -> str:
    """
    Wrap heading-only or thin markdown in the template shell so review can fill sections.
    """
    text = (body or "").strip()
    use_title = title or "Untitled note"
    if not text:
        return load_template_body(template, title=use_title)

    if _H2.search(text):
        shell = load_template_body(template, title=use_title)
        return merge_body_into_template(shell, text, title=use_title, template=template)

    if text.startswith("#"):
        lines = text.splitlines()
        h1 = lines[0].lstrip("#").strip()
        rest = "\n".join(lines[1:]).strip()
        use_title = h1 or use_title
        shell = load_template_body(template, title=use_title)
        if rest:
            return merge_body_into_template(shell, rest, title=use_title, template=template)
        return shell

    shell = load_template_body(template, title=use_title)
    return merge_body_into_template(shell, text, title=use_title, template=template)


def sparse_template_questions(
    plan: dict[str, Any],
    merged: str,
    raw_answers: dict[str, str],
    *,
    sparse: bool,
) -> list[dict[str, Any]]:
    """Ask user to fill required template sections that are still empty."""
    template = str(plan.get("template") or "mirror")
    questions = template_gap_questions(template, merged, raw_answers)

    if sparse and "template" not in raw_answers and template == "mirror" and word_count(str(plan.get("body") or "")) <= 30:
        questions.insert(
            0,
            {
                "id": "template",
                "prompt": "Which template should shape this note?",
                "options": ["mirror", "weekly", "meeting"],
                "suggested": template,
            },
        )

    return questions[:6]
