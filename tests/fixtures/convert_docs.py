"""Sample raw docs for convert planner / API heavy tests."""

from __future__ import annotations

# (id, raw markdown, expected when ready without answers)
READY_CASES: list[tuple[str, str, dict[str, str]]] = [
    (
        "mobile_player",
        """# Player architecture

KMP shared module layers the Android and iOS player.
Compose UI on mobile; Swift bridge on iOS.""",
        {"team": "Mobile", "topic_contains": "player"},
    ),
    (
        "qa_battery",
        """# UI test battery

Instrumented testing and manual validation scenarios for tablet layout.""",
        {"team": "QA"},
    ),
    (
        "tech_adr",
        """# System architecture

ADR for Filmnet standards and Detekt policy.""",
        {"team": "Tech"},
    ),
    (
        "general_jira",
        """# FS ticket workflow

JIRA labels and product guide for feature requests.""",
        {"team": "General"},
    ),
    (
        "weeklies_team",
        """---
team: Weeklies
topic: 2026
---

# Sprint digest

Weeklies status for the filmnet team.""",
        {"team": "Weeklies", "template": "weekly"},
    ),
    (
        "frontmatter_full",
        """---
title: Custom title
team: Mobile
topic: player
template: mirror
---

# Ignored H1

Body after frontmatter.""",
        {"team": "Mobile", "topic": "player", "title": "Custom title"},
    ),
    (
        "path_hint",
        """# Validation scenarios

See docs/testing/validation/ for manual QA flows.""",
        {"team": "QA", "topic": "testing"},
    ),
    (
        "devops",
        """# Release pipeline

CI/CD deploy steps for staging and production.""",
        {"team": "DevOps"},
    ),
    (
        "backend",
        """# gRPC services

Backend API service contracts.""",
        {"team": "Backend"},
    ),
    (
        "frontend",
        """# Web frontend

React components for the marketing site.""",
        {"team": "Frontend"},
    ),
]

NEEDS_TEAM_CASES: list[tuple[str, str]] = [
    ("vague", "# Notes\n\nA few bullets with no domain keywords."),
    ("minimal", "# Hello\n\nShort text."),
]

FARSI_MOBILE = """# معماری پلیر

لایه‌های پلیر برای اندروید و iOS با KMP.
تست رابط کاربری و اعتبارسنجی دستی."""

FARSI_PURE = """# یادداشت جلسه

چند نکته کوتاه بدون اصطلاحات فنی انگلیسی."""

FARSI_WEEKLY = """# گزارش هفتگی

خلاصه جلسه تیم موبایل این هفته."""

LONG_MOBILE = """# Filmnet KMP player layering

## Overview

Android Compose and iOS Swift share the player core via KMP.

## Layers

- Domain
- Data  
- UI

## Links

- docs/architecture/player/ARCHITECTURE.md
""" + "\n".join(f"- bullet point {i} about kotlin mobile" for i in range(80))
