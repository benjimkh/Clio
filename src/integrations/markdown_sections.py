"""Extract markdown sections for tier-1 vault/codebase queries."""

from __future__ import annotations

import re


def extract_markdown_section(body: str, heading: str) -> str:
    """Return body under a ##/### heading until the next heading at the same or higher level."""
    target = heading.strip().lower()
    if not body or not target:
        return ""

    lines = body.splitlines()
    matches: list[str] = []
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        match = re.match(r"^(#{2,6})\s+(.+?)\s*$", line)
        if not match:
            idx += 1
            continue
        level = len(match.group(1))
        title = match.group(2).strip().lower()
        if title == target or title.startswith(target):
            start = idx + 1
            start_level = level
            out: list[str] = []
            for inner in lines[start:]:
                inner_match = re.match(r"^(#{2,6})\s+", inner)
                if inner_match and len(inner_match.group(1)) <= start_level:
                    break
                out.append(inner)
            block = "\n".join(out).strip()
            if block:
                matches.append(block)
            idx = start
            continue
        idx += 1

    if not matches:
        return ""
    return max(matches, key=len)


def readme_feature_excerpt(text: str, *, max_chars: int = 2500) -> str:
    """Prefer README Feature Titles; keep a short intro when present."""
    if not text:
        return ""

    parts: list[str] = []
    intro: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            break
        if line.strip():
            intro.append(line)
    if intro:
        parts.append("\n".join(intro[:10]).strip())

    feature = extract_markdown_section(text, "Feature Titles")
    if feature:
        parts.append(f"## Feature Titles\n\n{feature}")

    combined = "\n\n".join(p for p in parts if p).strip()
    if combined:
        return combined[:max_chars]
    return text[:max_chars]


def remove_markdown_section(body: str, heading: str) -> str:
    """Remove a ## section (heading + body) from markdown."""
    marker = f"## {heading}"
    if marker not in body:
        return body
    lines = body.splitlines()
    start: int | None = None
    end = len(lines)
    level = 2
    for idx, line in enumerate(lines):
        if line.strip() == marker:
            start = idx
            break
    if start is None:
        return body
    for idx in range(start + 1, len(lines)):
        match = re.match(r"^(#{2,6})\s+", lines[idx])
        if match and len(match.group(1)) <= level:
            end = idx
            break
    kept = lines[:start] + lines[end:]
    return "\n".join(kept).rstrip() + "\n"


def replace_or_append_section(
    body: str,
    heading: str,
    content: str,
    *,
    insert_before: str | None = None,
) -> str:
    """Replace ## heading section or append (optionally before another heading)."""
    marker = f"## {heading}"
    new_block = f"{marker}\n\n{content.strip()}\n"
    if marker in body:
        lines = body.splitlines()
        start: int | None = None
        end = len(lines)
        level = 2
        for idx, line in enumerate(lines):
            if line.strip() == marker:
                start = idx
                break
        if start is None:
            return body.rstrip() + "\n\n" + new_block
        for idx in range(start + 1, len(lines)):
            match = re.match(r"^(#{2,6})\s+", lines[idx])
            if match and len(match.group(1)) <= level:
                end = idx
                break
        kept = lines[:start] + [new_block.rstrip()] + lines[end:]
        return "\n".join(kept).rstrip() + "\n"

    anchor = f"## {insert_before}" if insert_before else ""
    if anchor and anchor in body:
        return body.replace(anchor, new_block.rstrip() + "\n\n" + anchor, 1)
    return body.rstrip() + "\n\n" + new_block
