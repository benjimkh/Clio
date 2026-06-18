#!/usr/bin/env python3
"""Validate lean soul.md + SKILL.md index files."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE = ROOT / "knowledge"
SKILLS = ROOT / "skills"
SLUG = "clio"

MAX_SOUL_CHARS = 2800
MAX_SOUL_LINES = 35
MAX_SKILL_BODY_LINES = 28
MAX_CHANGELOG_LINES = 3

SOULS = [
    KNOWLEDGE / SLUG / "soul.md",
    KNOWLEDGE / "greeter" / "soul.md",
    KNOWLEDGE / "orchestrator" / "soul.md",
]


def _skill_body(text: str) -> str:
    if text.startswith("---"):
        end = text.find("---", 3)
        if end >= 0:
            return text[end + 3 :].strip()
    return text.strip()


def _changelog_lines(text: str) -> int:
    if "## Changelog" not in text:
        return 0
    block = text.split("## Changelog", 1)[1]
    return sum(1 for line in block.splitlines() if line.strip().startswith("-"))


def check_soul(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return [f"Missing {path.relative_to(ROOT)}"]
    text = path.read_text(encoding="utf-8")
    lines = text.count("\n") + 1
    if len(text) > MAX_SOUL_CHARS:
        errors.append(f"{len(text)} chars > {MAX_SOUL_CHARS}")
    if lines > MAX_SOUL_LINES:
        errors.append(f"{lines} lines > {MAX_SOUL_LINES}")
    if f"<!-- {SLUG}-soul-anchor" not in text:
        errors.append("missing soul anchor")
    for section in ("Identity", "Scope", "Rules", "References", "Changelog"):
        if f"## {section}" not in text:
            errors.append(f"missing ## {section}")
    if _changelog_lines(text) > MAX_CHANGELOG_LINES:
        errors.append("changelog too long")
    return errors


def check_skill(path: Path) -> list[str]:
    body = _skill_body(path.read_text(encoding="utf-8"))
    errors: list[str] = []
    if len(body) > 1800:
        errors.append(f"body {len(body)} chars > 1800")
    if body.count("\n") + 1 > MAX_SKILL_BODY_LINES:
        errors.append(f"body too many lines")
    if len(body) > 400 and "docs/" not in body:
        errors.append("large body without docs/ links")
    return errors


def main() -> int:
    print(f"{SLUG} souls + skills\n")
    ok = True
    for soul in SOULS:
        errs = check_soul(soul)
        rel = soul.relative_to(ROOT)
        if errs:
            ok = False
            print(f"  FAIL {rel}: {', '.join(errs)}")
        else:
            print(f"  OK   {rel}")
    for skill in sorted(SKILLS.glob("*/SKILL.md")):
        errs = check_skill(skill)
        rel = skill.relative_to(ROOT)
        if errs:
            ok = False
            print(f"  FAIL {rel}: {', '.join(errs)}")
        else:
            print(f"  OK   {rel}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
