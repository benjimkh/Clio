"""Obsidian template rendering — Steph Ango vault/Templates shells."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import vault_root_path

_TEMPLATE_FILES = {
    "mirror": "Filmnet mirrored note.md",
    "weekly": "Weekly digest.md",
    "reference": "Reference.md",
    "clipping": "Clipping.md",
    "meeting": "Meeting.md",
    "daily": "Daily link.md",
    "daily_journal": "Daily journal.md",
}

_FRONTMATTER_RE = re.compile(r"^---\s*\n.*?\n---\s*\n", re.DOTALL)
_VAR = re.compile(r"\{\{(\w+)(?::([^}]+))?\}\}")
_H2 = re.compile(r"^##\s", re.MULTILINE)
_SECTION_HEADING = re.compile(r"^## (.+?)\s*$", re.MULTILINE)
_SAFE_FILENAME = re.compile(r"[^\w.\-]+", re.UNICODE)
_TEAM_ROOT = "Filmnet"
_BOILERPLATE_LINK = re.compile(
    r"^\s*-\s*\[\[(?:README(?:\|[^\]]*)?|Categories/README(?:\|[^\]]*)?)\]\]\s*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class TemplateSectionSpec:
    heading: str
    required: bool
    prompt: str = ""

    @property
    def clarify_id(self) -> str:
        slug = self.heading.lower().replace(" / ", "_").replace(" ", "_")
        return f"clarify_{slug}"


_TEMPLATE_SECTIONS: dict[str, tuple[TemplateSectionSpec, ...]] = {
    "mirror": (
        TemplateSectionSpec(
            "Summary",
            True,
            "What is this note about? Write 2–4 sentences for **Summary**.",
        ),
        TemplateSectionSpec("Details", False),
        TemplateSectionSpec("Links", False),
    ),
    "weekly": (
        TemplateSectionSpec(
            "To-do",
            True,
            "What is the **single to-do theme** for this week?",
        ),
        TemplateSectionSpec(
            "Highlights",
            True,
            "Key **highlights** this week?",
        ),
        TemplateSectionSpec("Links", False),
    ),
    "meeting": (
        TemplateSectionSpec("Agenda", False),
        TemplateSectionSpec(
            "Notes",
            True,
            "What was discussed? Main **notes** from the meeting.",
        ),
        TemplateSectionSpec("Actions", False),
        TemplateSectionSpec("Links", False),
    ),
    "reference": (
        TemplateSectionSpec(
            "Summary",
            True,
            "What is this reference? One short **summary**.",
        ),
        TemplateSectionSpec("Thoughts", False),
        TemplateSectionSpec("Related", False),
    ),
    "clipping": (
        TemplateSectionSpec(
            "Summary",
            True,
            "Summarize this clipping in a few sentences.",
        ),
        TemplateSectionSpec("Quotes", False),
        TemplateSectionSpec("Related", False),
    ),
    "daily": (),
    "daily_journal": (
        TemplateSectionSpec("Highlights", False),
        TemplateSectionSpec(
            "Transcript",
            True,
            "Voice memo or meeting transcript for today.",
        ),
        TemplateSectionSpec("Journal", False),
        TemplateSectionSpec("Links", False),
    ),
}


def template_section_specs(template: str) -> tuple[TemplateSectionSpec, ...]:
    return _TEMPLATE_SECTIONS.get((template or "mirror").lower(), _TEMPLATE_SECTIONS["mirror"])


def section_user_content(md: str, heading: str) -> str:
    """Section body minus default vault-home boilerplate links."""
    raw = _extract_section(md, heading)
    lines = [line for line in raw.splitlines() if line.strip() and not _BOILERPLATE_LINK.match(line.strip())]
    return "\n".join(lines).strip()


def section_is_empty(md: str, heading: str) -> bool:
    return len(re.findall(r"\S+", section_user_content(md, heading))) == 0


def template_gap_questions(
    template: str,
    merged: str,
    raw_answers: dict[str, str],
) -> list[dict[str, Any]]:
    """
    Ask only for required template sections still missing after merge.
    Optional sections stay empty — no prompts.
    """
    content_answers = {k: v.strip() for k, v in raw_answers.items() if v and str(v).strip()}
    questions: list[dict[str, Any]] = []
    for spec in template_section_specs(template):
        if not spec.required or not spec.prompt:
            continue
        if spec.clarify_id in content_answers:
            continue
        if not section_is_empty(merged, spec.heading):
            continue
        questions.append(
            {
                "id": spec.clarify_id,
                "prompt": spec.prompt,
                "type": "text",
                "section": spec.heading,
                "suggested": "",
                "kind": "template_gap",
                "required": True,
            }
        )
    return questions


def apply_section_answers(body: str, answers: dict[str, str], questions: list[dict[str, Any]]) -> str:
    """Inject clarification answers into section headings; skip empty answers."""
    section_by_id = {q["id"]: q.get("section") for q in questions if q.get("section")}
    out = body
    appended: list[str] = []
    for qid, value in answers.items():
        if not qid.startswith("clarify_"):
            continue
        text = (value or "").strip()
        if not text:
            continue
        section = section_by_id.get(qid) or ""
        if not section:
            appended.append(f"- {text}")
            continue
        if re.search(rf"^##\s+{re.escape(section)}\s*$", out, re.MULTILINE | re.IGNORECASE):
            out = _inject_section(out, section, text)
        else:
            appended.append(f"## {section}\n\n{text}")
    if appended:
        out = out.rstrip() + "\n\n" + "\n\n".join(appended) + "\n"
    return out


def substitute_template_vars(text: str, *, now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)

    def repl(match: re.Match[str]) -> str:
        name = match.group(1)
        fmt = match.group(2)
        if name == "title":
            return match.group(0)
        if name == "date":
            if fmt:
                return now.strftime(_python_date_format(fmt))
            return now.strftime("%Y-%m-%d")
        if name == "time":
            if fmt:
                return now.strftime(_python_date_format(fmt))
            return now.strftime("%H:%M")
        return match.group(0)

    return _VAR.sub(repl, text)


def _python_date_format(obsidian_fmt: str) -> str:
    mapping = {
        "YYYY": "%Y",
        "YY": "%y",
        "MM": "%m",
        "DD": "%d",
        "HH": "%H",
        "mm": "%M",
        "ss": "%S",
        "WW": "%W",
    }
    out = obsidian_fmt
    for token, py in sorted(mapping.items(), key=lambda x: -len(x[0])):
        out = out.replace(token, py)
    return out


def slug_filename(title: str) -> str:
    base = title.strip()
    base = base.replace("—", " ").replace("–", " ").replace(",", " ")
    base = re.sub(r"\s+", " ", base)
    base = base.replace(" ", "-")
    base = _SAFE_FILENAME.sub("-", base)
    base = re.sub(r"-+", "-", base).strip("-")
    if not base:
        digest = hashlib.sha256(title.encode("utf-8")).hexdigest()[:10]
        base = f"note-{digest}"
    return base[:56] + ".md"


def _slug_token(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "general"


def vault_destination(
    template: str,
    *,
    title: str,
    team: str = "General",
    topic: str = "root",
) -> str:
    """
    Vault-relative path per docs/VAULT_STYLE.md (Steph Ango layout).

    Vault-native mirror / meeting / weekly → root; reference / clipping / daily → admin folders.
    Weeklies team digest → Filmnet/Weeklies/{topic}/ exception for tier-1 alignment.
    """
    template = (template or "mirror").lower()
    filename = slug_filename(title)

    if template == "reference":
        return f"References/{filename}"
    if template == "clipping":
        return f"Clippings/{filename}"
    if template == "daily":
        stem = title.strip() if re.fullmatch(r"\d{4}-\d{2}-\d{2}", title.strip()) else datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d")
        return f"Daily/{stem}.md"
    if template == "daily_journal":
        stem = title.strip() if re.fullmatch(r"\d{4}-\d{2}-\d{2}", title.strip()) else datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d")
        return f"{stem}-journal.md"
    if template == "weekly" and team == "Weeklies":
        return f"{_TEAM_ROOT}/Weeklies/{topic}/{filename}"
    return filename


def _template_path(template: str) -> Path:
    filename = _TEMPLATE_FILES.get(template, _TEMPLATE_FILES["mirror"])
    return vault_root_path() / "Templates" / filename


def load_template_raw(template: str, *, title: str, now: datetime | None = None) -> str:
    path = _template_path(template)
    if not path.is_file():
        return (
            f"---\ncreated: \"{datetime.now(timezone.utc).strftime('%Y-%m-%d')}\"\n---\n\n"
            f"# {title}\n\n## Summary\n\n## Links\n\n"
        )
    raw = path.read_text(encoding="utf-8")
    raw = substitute_template_vars(raw, now=now)
    return raw.replace("{{title}}", title)


def load_template_body(template: str, *, title: str) -> str:
    """Return template markdown body (no YAML) with date vars filled."""
    raw = load_template_raw(template, title=title)
    body = _FRONTMATTER_RE.sub("", raw).lstrip("\n")
    return body.rstrip() + "\n"


def _split_frontmatter(raw: str) -> tuple[str, str]:
    match = _FRONTMATTER_RE.match(raw)
    if not match:
        return "", raw.lstrip("\n")
    return match.group(0), raw[match.end() :].lstrip("\n")


def _enrich_frontmatter(fm: str, *, team: str, topic: str, template: str) -> str:
    """Add team/topic as plural tags + categories (Steph style) without sync mirror fields."""
    if template in {"reference", "clipping", "daily"}:
        return fm
    team_slug = _slug_token(team)
    topic_slug = _slug_token(topic)
    out = fm
    if team_slug not in out and team.lower() not in {"general", "root"}:
        out = out.replace("tags:\n", f"tags:\n  - {team_slug}\n", 1)
        out = out.replace("categories:\n", f"categories:\n  - {team_slug}\n", 1)
    if topic_slug not in out and topic_slug not in {"root", team_slug}:
        if f"  - {topic_slug}\n" not in out:
            out = out.replace("tags:\n", f"tags:\n  - {topic_slug}\n", 1)
    return out


def _extract_section(text: str, heading: str) -> str:
    pattern = rf"^##\s+{re.escape(heading)}\s*\n(.*?)(?=^##\s|\Z)"
    m = re.search(pattern, text, re.MULTILINE | re.DOTALL | re.IGNORECASE)
    return (m.group(1).strip() if m else "")


def _inject_section(body: str, heading: str, content: str) -> str:
    content = (content or "").strip()
    if not content:
        return body
    pattern = rf"(^##\s+{re.escape(heading)}\s*\n)(.*?)(?=^##\s|\Z)"

    def repl(match: re.Match[str]) -> str:
        existing = match.group(2).strip()
        if existing:
            return f"{match.group(1)}{existing}\n\n{content}\n"
        return f"{match.group(1)}{content}\n"

    if re.search(rf"^##\s+{re.escape(heading)}\s*$", body, re.MULTILINE | re.IGNORECASE):
        return re.sub(pattern, repl, body, count=1, flags=re.MULTILINE | re.DOTALL | re.IGNORECASE)
    return body


def append_section_content(body: str, heading: str, content: str) -> str:
    """Append markdown to a ## section (creates section if missing)."""
    content = (content or "").strip()
    if not content:
        return body
    if re.search(rf"^##\s+{re.escape(heading)}\s*$", body, re.MULTILINE | re.IGNORECASE):
        return _inject_section(body, heading, content)
    return body.rstrip() + f"\n\n## {heading}\n\n{content}\n"


def _merge_sections(template_body: str, user_body: str) -> str:
    out = template_body
    matched_any = False
    orphan_blocks: list[str] = []
    for match in _SECTION_HEADING.finditer(user_body):
        heading = match.group(1).strip()
        content = _extract_section(user_body, heading)
        if not content:
            continue
        if re.search(rf"^##\s+{re.escape(heading)}\s*$", out, re.MULTILINE | re.IGNORECASE):
            out = _inject_section(out, heading, content)
            matched_any = True
        else:
            orphan_blocks.append(f"### {heading}\n\n{content}")

    if orphan_blocks:
        first = orphan_blocks[0]
        first_text = first.split("\n\n", 1)[-1] if first.startswith("###") else first
        if re.search(r"^##\s+Summary\s*$", out, re.MULTILINE | re.IGNORECASE):
            out = _inject_section(out, "Summary", first_text)
        if len(orphan_blocks) > 1:
            blob = "\n\n".join(orphan_blocks[1:])
            if re.search(r"^##\s+Details\s*$", out, re.MULTILINE | re.IGNORECASE):
                out = _inject_section(out, "Details", blob)
            else:
                out = out.rstrip() + "\n\n" + blob + "\n"
        elif not re.search(r"^## Summary\s*$", out, re.MULTILINE | re.IGNORECASE):
            if re.search(r"^##\s+Details\s*$", out, re.MULTILINE | re.IGNORECASE):
                out = _inject_section(out, "Details", first_text)
            else:
                out = out.rstrip() + "\n\n" + first + "\n"
    elif not matched_any and user_body.strip():
        section = "Summary"
        if re.search(rf"^## {re.escape(section)}\s*$", out, re.MULTILINE | re.IGNORECASE):
            out = _inject_section(out, section, user_body.strip())
    return out


def _default_section_for_template(template: str) -> str:
    return {
        "reference": "Summary",
        "clipping": "Summary",
        "meeting": "Notes",
        "weekly": "Highlights",
        "daily_journal": "Transcript",
    }.get(template, "Summary")


def merge_body_into_template(
    template_body: str,
    user_body: str,
    *,
    title: str,
    template: str = "mirror",
) -> str:
    """Place user markdown into the template shell — never drop template sections."""
    user_body = (user_body or "").strip()
    if not user_body:
        return template_body

    if "{{body}}" in template_body:
        return template_body.replace("{{body}}", user_body)

    if _H2.search(user_body):
        return _merge_sections(template_body, user_body)

    if user_body.lstrip().startswith("#"):
        lines = user_body.splitlines()
        rest = "\n".join(lines[1:]).strip()
        if rest and _H2.search(rest):
            return _merge_sections(template_body, rest)
        section = _default_section_for_template(template)
        payload = rest or lines[0].lstrip("#").strip() or title
        merged = _inject_section(template_body, section, payload)
        if merged == template_body and payload:
            if "{{body}}" in template_body:
                return template_body.replace("{{body}}", payload)
            if re.search(rf"^## {re.escape(section)}\s*$", template_body, re.MULTILINE | re.IGNORECASE):
                merged = _inject_section(template_body, section, payload)
            else:
                merged = template_body.rstrip() + f"\n\n{payload}\n"
        return merged

    section = _default_section_for_template(template)
    merged = _inject_section(template_body, section, user_body)
    if merged == template_body:
        if "{{body}}" in template_body:
            return template_body.replace("{{body}}", user_body)
        if re.search(rf"^## {re.escape(section)}\s*$", template_body, re.MULTILINE | re.IGNORECASE):
            merged = _inject_section(template_body, section, user_body)
        elif re.search(r"^## Summary\s*$", template_body, re.MULTILINE | re.IGNORECASE):
            merged = _inject_section(template_body, "Summary", user_body)
        else:
            merged = f"# {title}\n\n{user_body}\n"
    return merged


def render_native_note(
    template: str,
    *,
    title: str,
    user_body: str,
    team: str = "General",
    topic: str = "root",
    note_at: datetime | None = None,
) -> str:
    """Full note: template frontmatter + Steph Ango body shell with user content merged."""
    raw = load_template_raw(template, title=title, now=note_at)
    fm, template_body = _split_frontmatter(raw)
    fm = _enrich_frontmatter(fm, team=team, topic=topic, template=template)
    merged_body = merge_body_into_template(
        template_body,
        user_body,
        title=title,
        template=template,
    )
    if fm:
        return fm.rstrip() + "\n" + merged_body.rstrip() + "\n"
    return merged_body.rstrip() + "\n"
