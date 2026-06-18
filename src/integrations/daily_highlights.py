"""Tier-1 (+ optional tier-2) highlights from daily journal transcripts."""

from __future__ import annotations

import re
from typing import Any

from src.config import vault_root_path
from src.integrations.daily_journal import journal_relative, today_iso
from src.integrations.lmstudio import LMStudioError, run_lmstudio
from src.integrations.prompt_loader import load_prompt
from src.integrations.vault_templates import append_section_content, section_is_empty, section_user_content
from src.integrations.vault_writer import write_note

_TIMESTAMP = re.compile(r"^###\s+(\d{1,2}:\d{2})\s*$", re.MULTILINE)
_SENTENCE = re.compile(r"[^.!?؟。\n]+[.!?؟]?")
_RELEASE = re.compile(
    r"\b(?:release|hotfix|deploy|version|v?\d+\.\d+(?:\.\d+)?|"
    r"ریلیز|هاتفیکس|نسخه|ورژن)\b",
    re.I,
)


def _first_meaningful_line(text: str, *, max_len: int = 140) -> str:
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if len(line) > max_len:
            return line[: max_len - 1].rstrip() + "…"
        return line
    m = _SENTENCE.search(text.replace("\n", " "))
    if m:
        s = m.group(0).strip()
        return s[:max_len] + ("…" if len(s) > max_len else "")
    return ""


def _summarize_block(content: str) -> str:
    content = content.strip()
    if not content:
        return ""
    if _RELEASE.search(content):
        return _first_meaningful_line(content, max_len=160)
    return _first_meaningful_line(content, max_len=120)


def extract_highlights_rules(transcript: str, *, max_bullets: int = 8) -> str:
    """Extract highlight bullets from transcript without an LLM."""
    text = (transcript or "").strip()
    if not text:
        return ""

    bullets: list[str] = []
    parts = _TIMESTAMP.split(text)
    if len(parts) > 1:
        for i in range(1, len(parts), 2):
            stamp = parts[i]
            body = parts[i + 1] if i + 1 < len(parts) else ""
            summary = _summarize_block(body)
            if summary:
                bullets.append(f"- **{stamp}** — {summary}")
    else:
        for para in re.split(r"\n\s*\n", text):
            summary = _summarize_block(para)
            if summary:
                bullets.append(f"- {summary}")

    return "\n".join(bullets[:max_bullets]).strip()


def _normalize_llm_bullets(raw: str) -> str:
    lines: list[str] = []
    for line in (raw or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if not line.startswith("- "):
            line = f"- {line.lstrip('•*- ')}"
        lines.append(line)
    return "\n".join(lines[:8]).strip()


def extract_highlights_llm(transcript: str) -> str:
    system = load_prompt("daily-highlights-system.md")
    prompt = f"Transcript:\n\n{(transcript or '').strip()[:8000]}"
    result = run_lmstudio(
        prompt,
        system=system,
        max_tokens=600,
        temperature=0.2,
        usage_agent="highlights",
        usage_route="daily_highlights",
    )
    return _normalize_llm_bullets(result.text)


def _set_section(note: str, heading: str, content: str) -> str:
    content = (content or "").strip()
    pattern = rf"(?ms)^## {re.escape(heading)}\s*\n.*?(?=^## |\Z)"
    block = f"## {heading}\n\n{content}\n"
    if re.search(rf"^## {re.escape(heading)}\s*$", note, re.MULTILINE | re.IGNORECASE):
        return re.sub(pattern, block, note, count=1)
    return append_section_content(note, heading, content)


def update_daily_highlights(
    *,
    date: str | None = None,
    use_llm: bool = False,
    replace: bool = False,
) -> dict[str, Any]:
    """Fill ## Highlights on a daily journal from ## Transcript."""
    day = (date or today_iso()).strip()
    path = vault_root_path() / journal_relative(day)
    if not path.is_file():
        raise ValueError(f"No daily journal for {day}")

    note = path.read_text(encoding="utf-8")
    transcript = section_user_content(note, "Transcript")
    if not transcript:
        raise ValueError("Transcript section is empty — save a recording first.")

    if use_llm:
        try:
            highlights = extract_highlights_llm(transcript)
        except LMStudioError as exc:
            raise ValueError(str(exc)) from exc
    else:
        highlights = extract_highlights_rules(transcript)

    if not highlights:
        raise ValueError("Could not extract highlights from transcript.")

    was_empty = section_is_empty(note, "Highlights")
    if was_empty or replace:
        updated = _set_section(note, "Highlights", highlights)
    else:
        existing = section_user_content(note, "Highlights")
        updated = _set_section(note, "Highlights", f"{existing}\n\n{highlights}")

    write_note(path, updated)
    return {
        "date": day,
        "vault_path": journal_relative(day),
        "highlights": highlights,
        "method": "llm" if use_llm else "rules",
        "replaced": replace or was_empty,
    }
