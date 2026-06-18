"""Tier-1 entity / person queries — vault search before graphify (0 LLM)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.config import vault_root_path
from src.integrations.people_index import lookup_people
from src.integrations.vault_browser import _parse_frontmatter, vault_search

_WHO_IS = re.compile(
    r"^\s*(?:who\s+is|who'?s|who're)\s+(.+?)\s*\??\s*$",
    re.I,
)
_WHO_IS_FA = re.compile(r"^\s*(.+?)\s+کی(?:ه|ست)?\s*\??\s*$")
_WHO_IS_FA_LEAD = re.compile(r"^\s*کی(?:ه|ست)\s+(.+?)\s*\??\s*$")
_TELL_ABOUT = re.compile(r"^\s*tell me about\s+(.+?)\s*\??\s*$", re.I)
_ROLE_QUERY = re.compile(
    r"^\s*(?:what(?:'s| is)\s+)?(.+?)'s\s+role\s*\??\s*$",
    re.I,
)
_ROLE_OF = re.compile(r"^\s*role of\s+(.+?)\s*\??\s*$", re.I)
_PRONOUNS = frozenset(
    {
        "he",
        "she",
        "they",
        "him",
        "her",
        "them",
        "it",
        "ze",
        "hir",
        "em",
        "xe",
        "اون",
        "او",
        "ایشون",
    }
)
_NAME_TOKEN_RE = re.compile(
    r"^(?:[A-Za-z][A-Za-z'-]*|[\u0600-\u06FF][\u0600-\u06FF\u200c\u200d'-]*)$",
)
_FA_QUERY_ALIASES = {
    "بنیامین": "benyamin",
    "فرزان": "farzan",
    "فارزان": "farzan",
}
_FA_STOP_WORDS = frozenset({"کیه", "کیست", "چیه", "چیست"})
_PERSON_HEADLINE = re.compile(r"^\*\*([^—*\n]+)\s*—", re.M)
_TOPIC_START = re.compile(
    r"^\s*(?:what|how|where|when|why|explain|describe|tell|show|find|list|run|sync)\b",
    re.I,
)
_TOPIC_WORDS = frozenset(
    {
        "jira",
        "player",
        "testing",
        "test",
        "deep",
        "linking",
        "navigation",
        "architecture",
        "standards",
        "obsidian",
        "vault",
        "labels",
        "label",
        "ticket",
        "graph",
        "graphify",
        "sync",
        "detekt",
        "guide",
        "docs",
        "doc",
        "filmnet",
        "backend",
        "frontend",
        "mobile",
        "clean",
        "layers",
        "properties",
    }
)
_PERSON_DOC_HINTS = (
    "teams-organization",
    "ownership-map",
    "company-product-context",
    "ownership-and-approval",
    "approval-rules",
)


def _strip_wikilinks(text: str) -> str:
    cleaned = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", text or "")
    return re.sub(r"\[\[([^\]]+)\]\]", r"\1", cleaned)


def _clean_person_label(raw: str) -> str:
    line = re.sub(r"\*\*", "", raw or "")
    line = re.sub(r"^Name:\s*", "", line, flags=re.I).strip()
    return _strip_wikilinks(line).strip(" *_")


def person_headline(name: str, *, role: str | None = None) -> str:
    rows = lookup_people(name)
    if rows:
        row = rows[0]
        display = str(row.get("name") or name).strip()
        row_role = str(row.get("role") or role or "").strip()
        if row_role:
            return f"{display} — {row_role}"
        return display
    if role:
        return f"{name.title()} — {role}"
    return name.title()


def is_person_query_result(result: dict[str, Any] | None) -> bool:
    if not result or not result.get("entity_query"):
        return False
    route = str(result.get("query_route") or "")
    return "person" in route or route in {"person_index", "person_search", "person_clarify"}


def format_person_chat_reply(result: dict[str, Any]) -> str:
    """Tier-1 person answer — prose summary + source refs (0 LLM)."""
    from src.integrations.graphify_query_result import format_graphify_chat_reply

    starts = (result.get("summary") or {}).get("starts") or []
    lookup_name = str(starts[0] if starts else "").strip()
    rows = lookup_people(lookup_name) if lookup_name else []

    if rows:
        row = rows[0]
        display = str(row.get("name") or lookup_name)
        role = str(row.get("role") or "").strip()
        source = str(row.get("vault_path") or "")
        summary = f"**{display}**"
        if role:
            summary += f" is **{role}** at FilmNet."
        else:
            summary += " is listed in the FilmNet team directory."
        responsibilities = _load_responsibility_bullets(source, after_line=int(row.get("line") or 0))
        if responsibilities:
            summary += " Responsibilities include " + ", ".join(responsibilities[:5]) + "."
        if source:
            summary += f"\n\nCanonical source: `{source}`"
    else:
        headline = str(result.get("headline") or lookup_name.title())
        summary = f"**{_strip_wikilinks(headline)}**"

    refs = format_graphify_chat_reply(result)
    ref_lines = refs.splitlines()
    if ref_lines and ref_lines[0].startswith("**"):
        ref_lines = ref_lines[2:]  # drop duplicate headline block
    return f"{summary}\n\n" + "\n".join(ref_lines).strip()


def _load_responsibility_bullets(vault_path: str, *, after_line: int = 0, limit: int = 6) -> list[str]:
    path = vault_root_path() / vault_path
    if not path.is_file() or not after_line:
        return []
    try:
        text = path.read_text(encoding="utf-8")
        _, body = _parse_frontmatter(text)
    except OSError:
        return []
    lines = body.splitlines()
    section_start = 0
    anchor = min(after_line - 1, len(lines) - 1)
    for i in range(anchor, -1, -1):
        if re.match(r"^###\s+", lines[i].strip()):
            section_start = i
            break
    bullets: list[str] = []
    in_resp = False
    for raw in lines[section_start:]:
        line = raw.strip()
        if re.match(r"^###\s+Responsibilities\s*$", line, re.I) or re.match(
            r"^Responsibilities:\s*$", line, re.I
        ):
            in_resp = True
            continue
        if in_resp and re.match(r"^###\s+", line):
            break
        if in_resp and line.startswith("- "):
            item = _clean_person_label(line[2:].strip())
            if item:
                bullets.append(item)
        if len(bullets) >= limit:
            break
    return bullets


def _normalize_question(q: str) -> str:
    return (q or "").strip().rstrip("?؟").strip()


def normalize_query_name(name: str) -> str:
    """Map common Persian first names to Latin aliases for people index lookup."""
    n = (name or "").strip().replace("\u200c", " ")
    if not n:
        return n
    parts: list[str] = []
    for part in n.split():
        key = part.strip()
        parts.append(_FA_QUERY_ALIASES.get(key, part))
    return " ".join(parts)


def parse_person_name(question: str) -> str | None:
    q = _normalize_question(question)
    for pattern in (_WHO_IS, _WHO_IS_FA, _WHO_IS_FA_LEAD):
        m = pattern.match(q)
        if not m:
            continue
        name = m.group(1).strip()
        if len(name) < 2:
            return None
        if name.lower() in _PRONOUNS or name in _PRONOUNS:
            return name
        return normalize_query_name(name)
    return None


def is_person_pronoun(name: str) -> bool:
    n = (name or "").strip()
    return n.lower() in _PRONOUNS or n in _PRONOUNS


def last_person_from_history(history: list[dict[str, str]] | None) -> str | None:
    """Most recent person name from chat turns (tier-1, no LLM)."""
    if not history:
        return None
    for turn in reversed(history):
        content = (turn.get("content") or "").strip()
        if not content:
            continue
        role = turn.get("role")
        if role == "user":
            name = extract_person_name(content)
            if name and not is_person_pronoun(name):
                return name
        elif role == "assistant":
            for match in _PERSON_HEADLINE.finditer(content):
                candidate = match.group(1).strip()
                if candidate and not is_person_pronoun(candidate) and len(candidate) >= 2:
                    return candidate
    return None


def resolve_person_question(
    question: str,
    history: list[dict[str, str]] | None = None,
    *,
    last_entity: str | None = None,
) -> tuple[str | None, str | None]:
    """
    Resolve pronouns in who-is questions using recent chat context.

    Returns (resolved_question, clarification_message).
    """
    name = parse_person_name(question)
    if not name or not is_person_pronoun(name):
        return question, None

    resolved = last_person_from_history(history)
    if not resolved and last_entity:
        resolved = last_entity.strip()
    if not resolved:
        return None, "Which person did you mean? Ask `who is <name>` first, then you can say `who is he?`."

    rewritten = re.sub(
        r"^\s*(who\s+is|who'?s|who're)\s+.+?\??\s*$",
        lambda m: f"{m.group(1)} {resolved}",
        (question or "").strip(),
        flags=re.I,
    )
    if not rewritten.endswith("?"):
        rewritten += "?"
    return rewritten, None


def _clarification_result(message: str) -> dict[str, Any]:
    return {
        "answer": f"(person query: {message})",
        "headline": message,
        "summary": {"algorithm": "person_clarify", "depth": 0, "starts": [], "node_count": 0},
        "documents": [],
        "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        "entity_query": True,
        "query_route": "person_clarify",
    }


def _person_doc_rank(vault_path: str) -> int:
    lower = vault_path.lower()
    for idx, hint in enumerate(_PERSON_DOC_HINTS):
        if hint in lower:
            return idx
    if "filmnet-kb" in lower and "company" in lower:
        return len(_PERSON_DOC_HINTS)
    if "references/" in lower:
        return len(_PERSON_DOC_HINTS) + 1
    return len(_PERSON_DOC_HINTS) + 5


def _snippet_lines(body: str, name: str, *, limit: int = 4) -> list[dict[str, Any]]:
    terms = [t for t in re.split(r"\s+", name.strip()) if len(t) >= 2]
    primary = terms[0].lower() if terms else name.lower()
    sections: list[dict[str, Any]] = []
    for line_num, raw in enumerate(body.splitlines(), start=1):
        line = raw.strip()
        if not line or primary not in line.lower():
            continue
        if len(terms) > 1 and not all(t.lower() in line.lower() for t in terms):
            # Allow partial match on multi-word names if primary matches strongly
            if terms[-1].lower() not in line.lower():
                continue
        label = re.sub(r"^#+\s*", "", line)
        label = _clean_person_label(label) or line[:120]
        sections.append({"label": label, "location": f"L{line_num}", "community": None})
        if len(sections) >= limit:
            break
    return sections


def _load_body(vault_path: str) -> str:
    path = vault_root_path() / vault_path
    if not path.is_file():
        return ""
    try:
        text = path.read_text(encoding="utf-8")
        _, body = _parse_frontmatter(text)
        return body
    except OSError:
        return ""


def parse_bare_person_name(question: str) -> str | None:
    """Bare names in Graph tab / Query — e.g. 'Farzan dalaie' without 'who is'."""
    q = _normalize_question(question)
    if (
        not q
        or _WHO_IS.match(q)
        or _WHO_IS_FA.match(q)
        or _WHO_IS_FA_LEAD.match(q)
        or _TOPIC_START.match(q)
    ):
        return None
    tokens = q.split()
    if not 1 <= len(tokens) <= 4:
        return None
    for tok in tokens:
        bare = tok.rstrip("?؟")
        if not _NAME_TOKEN_RE.fullmatch(bare):
            return None
        lower = bare.lower()
        if (
            lower in _PRONOUNS
            or bare in _PRONOUNS
            or lower in _TOPIC_WORDS
            or bare in _FA_STOP_WORDS
        ):
            return None
        if bare.upper() == bare and len(bare) >= 3 and not re.search(r"[\u0600-\u06FF]", bare):
            return None
    return normalize_query_name(q)


def _looks_like_person_subject(subject: str) -> bool:
    q = (subject or "").strip().rstrip("?").strip()
    if not q or len(q) < 2:
        return False
    if is_person_pronoun(q):
        return False
    if lookup_people(q):
        return True
    return parse_bare_person_name(q) is not None


def _subject_from_patterns(question: str) -> str | None:
    q = (question or "").strip()
    for pattern in (_TELL_ABOUT, _ROLE_QUERY, _ROLE_OF):
        m = pattern.match(q)
        if not m:
            continue
        subject = m.group(1).strip()
        if _looks_like_person_subject(subject):
            return subject
    return None


def extract_person_name(question: str) -> str | None:
    name = parse_person_name(question)
    if name and not is_person_pronoun(name):
        return name
    subject = _subject_from_patterns(question)
    if subject:
        return subject
    return parse_bare_person_name(question)


def _result_from_index(name: str, rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not rows:
        return None

    documents: list[dict[str, Any]] = []
    for row in rows[:10]:
        vault_path = str(row.get("vault_path") or "")
        if not vault_path:
            continue
        source_file = vault_path
        if vault_path.startswith("Filmnet/"):
            source_file = "/".join(vault_path.split("/")[1:])
        role = str(row.get("role") or "").strip()
        snippet = str(row.get("snippet") or role or row.get("name") or "")
        line = row.get("line")
        location = f"L{line}" if line else ""
        label = _clean_person_label(snippet) if snippet else str(row.get("name") or name)
        if role and role.lower() not in label.lower():
            label = f"{row.get('name')} — {role}"[:120]
        documents.append(
            {
                "source_file": source_file,
                "vault_path": vault_path,
                "sections": [{"label": label, "location": location, "community": None}],
            }
        )

    if not documents:
        return None

    top = rows[0]
    display = str(top.get("name") or name)
    role = str(top.get("role") or "").strip()
    headline = f"{display} — {role}" if role else f"{display} — people index"
    return {
        "answer": f"(person index: {display})",
        "headline": headline[:120],
        "summary": {
            "algorithm": "person_index",
            "depth": 0,
            "starts": [display],
            "node_count": len(documents),
        },
        "documents": documents,
        "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        "entity_query": True,
        "query_route": "person_index",
    }


def _search_person_by_name(name: str) -> dict[str, Any] | None:
    indexed = _result_from_index(name, lookup_people(name))
    if indexed is not None:
        return indexed

    hits = vault_search(name, include_body=True, limit=25)
    results = hits.get("results") or []
    if not results:
        return None

    primary = name.split()[0].lower()
    matched: list[dict[str, Any]] = []
    for row in results:
        vault_path = str(row.get("vault_path") or "")
        body = _load_body(vault_path)
        if primary not in body.lower() and primary not in vault_path.lower():
            snippet = str(row.get("snippet") or "")
            if primary not in snippet.lower():
                continue
        sections = _snippet_lines(body, name) if body else []
        if not sections and row.get("snippet"):
            sections = [{"label": str(row["snippet"]).strip()[:160], "location": "", "community": None}]
        if not sections:
            continue
        source_file = vault_path
        if vault_path.startswith("Filmnet/"):
            source_file = "/".join(vault_path.split("/")[1:])
        matched.append(
            {
                "source_file": source_file,
                "vault_path": vault_path,
                "sections": sections,
                "_rank": _person_doc_rank(vault_path),
            }
        )

    if not matched:
        return None

    matched.sort(key=lambda d: (d["_rank"], d["vault_path"]))
    for doc in matched:
        doc.pop("_rank", None)

    top = matched[0]
    indexed = lookup_people(name)
    if indexed:
        headline = person_headline(name)
    else:
        best_line = _clean_person_label(str((top.get("sections") or [{}])[0].get("label", "")))
        headline = f"{name.title()} — {len(matched)} doc(s) in vault"
        if best_line and len(best_line) > 3:
            headline = f"{name.title()} — {best_line[:100]}"

    return {
        "answer": f"(person query: {name})",
        "headline": headline,
        "summary": {
            "algorithm": "person_search",
            "depth": 0,
            "starts": [name],
            "node_count": sum(len(d.get("sections") or []) for d in matched),
        },
        "documents": matched[:10],
        "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        "entity_query": True,
        "query_route": "person_search",
    }


def person_query_result(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any] | None:
    """Return graphify-shaped result for person names (who-is or bare name)."""
    resolved_q, clarify = resolve_person_question(question, history)
    if clarify:
        return _clarification_result(clarify)
    if not resolved_q:
        return None

    name = extract_person_name(resolved_q)
    if not name:
        return None

    return _search_person_by_name(name)
