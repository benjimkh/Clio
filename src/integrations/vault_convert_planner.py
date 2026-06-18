"""Infer vault layout from pasted raw markdown — 0 LLM; ask only when unclear."""

from __future__ import annotations

import re
from typing import Any

from src.config import load_vault_map
from src.integrations.learned_convert import boost_team_scores, preference_hints
from src.integrations.profile_memory import memory_hints
from src.integrations.vault_convert_prose import (
    derive_prose_title,
    infer_topic_from_content,
    is_prose_paste,
    is_release_memo,
    is_weak_topic,
    looks_like_raw_sentence_title,
    score_topics,
    topic_picker_options,
)
from src.integrations.vault_templates import slug_filename, vault_destination

_FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_FM_KV = re.compile(r"^([\w_-]+):\s*(.+)$", re.MULTILINE)
_H1 = re.compile(r"^#\s+(.+)$", re.MULTILINE)
_PATH_HINT = re.compile(r"(?:docs/|Filmnet/)([A-Za-z]+)/(?:[A-Za-z0-9_-]+/)?", re.I)
_SAFE_TOPIC = re.compile(r"[^a-z0-9_-]+")

_TEAM_KEYWORDS: dict[str, list[str]] = {
    "Mobile": [
        r"\bkmp\b",
        r"\bios\b",
        r"\bandroid\b",
        r"\bplayer\b",
        r"\bmobile\b",
        r"\bcompose\b",
        r"\bswift\b",
        r"\bkotlin\b",
        r"\bfilmnet-kmp\b",
        r"\blive\b",
        r"\btv\b",
        r"\bfeature\b",
        r"لایو",
        r"فیچر",
        r"پلیر",
        r"اندروید",
        r"موبایل",
        r"اپ\s*تی\s*وی",
    ],
    "QA": [
        r"\bqa\b",
        r"\btest(?:ing|s)?\b",
        r"\bvalidation\b",
        r"\bmanual\s+scenario",
        r"\binstrumented\b",
        r"\bui\s+test",
        r"تست",
        r"آزمون",
        r"اعتبارسنجی",
    ],
    "Tech": [
        r"\barchitecture\b",
        r"\bstandard(?:s)?\b",
        r"\bdetekt\b",
        r"\badr\b",
    ],
    "General": [
        r"\bjira\b",
        r"\bproduct\b",
        r"\bkb\b",
        r"\bguide\b",
        r"\bfeature\b",
    ],
    "Weeklies": [
        r"\bweekly\b",
        r"\bweeklies\b",
        r"\bstandup\b",
        r"\bsprint\s+digest\b",
        r"\bstatus\s+report\b",
        r"هفتگی",
        r"گزارش\s+هفتگی",
        r"جلسه",
    ],
    "Frontend": [r"\bfrontend\b", r"\bweb\b", r"\breact\b", r"\bvue\b"],
    "Backend": [r"\bbackend\b", r"\bapi\b", r"\bservice\b", r"\bgrpc\b"],
    "DevOps": [r"\bci\b", r"\bcd\b", r"\bpipeline\b", r"\brelease\b", r"\bdeploy\b", r"\bhotfix\b"],
    "Infra": [r"\binfra\b", r"\bkubernetes\b", r"\bk8s\b", r"\bterraform\b"],
    "Archive": [r"\barchive\b", r"\bdeprecated\b", r"\blegacy\b"],
}

_WEEKLY_HINTS = [r"\bweekly\b", r"\bstandup\b", r"\bsprint\b", r"\bdigest\b", r"\bweeklies\b"]


def _teams() -> list[str]:
    cfg = load_vault_map()
    raw = cfg.get("teams") or []
    return [str(t) for t in raw if t]


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    match = _FRONTMATTER.match(text)
    if not match:
        return {}, text
    meta: dict[str, str] = {}
    for line in match.group(1).splitlines():
        m = _FM_KV.match(line.strip())
        if m:
            meta[m.group(1).lower()] = m.group(2).strip().strip('"').strip("'")
    return meta, text[match.end() :].lstrip("\n")


def _extract_title(body: str, fm: dict[str, str], *, prose: bool = False) -> str:
    if fm.get("title"):
        return fm["title"].strip()
    for m in _H1.finditer(body):
        title = m.group(1).strip()
        if title:
            return title
    if prose:
        derived = derive_prose_title(body)
        if derived:
            return derived
    for line in body.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith(("#", "```", "-", "*", ">")):
            if len(stripped) > 64:
                derived = derive_prose_title(stripped)
                if derived:
                    return derived
            return stripped[:80]
    return "Untitled note"


def _team_picker_options(
    teams: list[str],
    scores: list[tuple[str, int]],
    suggested: str,
    *,
    limit: int | None = None,
) -> list[str]:
    ordered: list[str] = []
    if suggested in teams:
        ordered.append(suggested)
    for team, score in scores:
        if score > 0 and team in teams and team not in ordered:
            ordered.append(team)
    for team in teams:
        if team not in ordered:
            ordered.append(team)
    if limit is not None:
        return ordered[:limit]
    return ordered


def _score_teams(text: str, teams: list[str]) -> list[tuple[str, int]]:
    lower = text.lower()
    scores: list[tuple[str, int]] = []
    for team in teams:
        patterns = _TEAM_KEYWORDS.get(team, [])
        score = sum(1 for p in patterns if re.search(p, lower, re.I))
        if team.lower() in lower:
            score += 2
        scores.append((team, score))
    scores.sort(key=lambda x: (-x[1], x[0]))
    return scores


def _slug_topic(value: str) -> str:
    s = value.strip().lower().replace(" ", "_")
    s = _SAFE_TOPIC.sub("_", s).strip("_")
    return (s[:48] or "root")


def _layout_hint(
    *,
    prose: bool,
    release: bool,
    team: str,
    topic: str,
    fm: dict[str, str],
    ambiguous_team: bool,
) -> list[str]:
    hints: list[str] = []
    if fm:
        hints.append("Layout from YAML frontmatter.")
        return hints
    if release:
        hints.append(f"Release memo → {team} · topic {topic}.")
    elif prose:
        hints.append(f"Voice/prose note → {team} · topic {topic}.")
    else:
        hints.append(f"Inferred layout → {team} · topic {topic}.")
    if ambiguous_team:
        hints.append("Confirm team folder below.")
    return hints[:2]


def _pick_template(team: str, text: str, fm: dict[str, str]) -> str:
    explicit = (fm.get("template") or "").lower()
    if explicit in {"mirror", "weekly"}:
        return explicit
    if team == "Weeklies":
        return "weekly"
    lower = text.lower()
    if any(re.search(p, lower, re.I) for p in _WEEKLY_HINTS):
        return "weekly"
    return "mirror"


def plan_vault_convert(
    raw: str,
    *,
    answers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Build a vault write plan from pasted markdown."""
    answers = {k: v.strip() for k, v in (answers or {}).items() if v and str(v).strip()}
    text = (raw or "").strip()
    teams = _teams() or list(_TEAM_KEYWORDS.keys())

    if len(text) < 12:
        return {
            "ready": False,
            "plan": None,
            "questions": [],
            "hints": ["Paste at least a few lines of markdown."],
        }

    fm, body = _parse_frontmatter(text)
    daily_mode = answers.get("mode") == "daily" or answers.get("template") == "daily_journal"
    if daily_mode:
        from src.integrations.daily_journal import daily_status, today_iso

        day = today_iso()
        status = daily_status(date=day)
        prose = is_prose_paste(body, fm)
        plan = {
            "title": day,
            "team": "General",
            "topic": "dailies",
            "template": "daily_journal",
            "body": body,
            "filename": f"{day}-journal.md",
            "vault_path": status["journal_path"],
            "prose": prose,
            "append": status["journal_exists"],
        }
        hints = [
            "Daily journal → transcript under ## Transcript with timestamp.",
            f"Daily stub [[{day}]] {'exists' if status['stub_exists'] else 'will be created'}.",
        ]
        if status["journal_exists"]:
            hints.insert(0, f"Appending to {status['journal_path']} (today's journal).")
        return {
            "ready": True,
            "plan": plan,
            "questions": [],
            "hints": hints,
            "confidence": {"team": "high"},
        }

    prose = is_prose_paste(body, fm)
    title = _extract_title(body, fm, prose=prose)
    release = is_release_memo(f"{title}\n{body}")

    team = answers.get("team") or fm.get("team") or ""
    topic = answers.get("topic") or fm.get("topic") or ""
    template_answer = answers.get("template") or ""

    scores = _score_teams(f"{title}\n{body}", teams)
    scores = boost_team_scores(scores, f"{title}\n{body}")
    top_team, top_score = scores[0] if scores else ("General", 0)
    second_score = scores[1][1] if len(scores) > 1 else 0

    if not team:
        if top_score >= 2 and top_score > second_score:
            team = top_team
        elif top_score == 0:
            team = "General"
        else:
            team = top_team

    if team not in teams:
        for t in teams:
            if t.lower() == team.lower():
                team = t
                break
        else:
            team = "General"

    if not topic:
        topic, _ = infer_topic_from_content(title, body, fm)
        topic = _slug_topic(topic)

    template = template_answer or _pick_template(team, f"{title}\n{body}", fm)

    questions: list[dict[str, Any]] = []
    team_question_added = False
    ambiguous_team = False

    if "team" not in answers and top_score > 0 and top_score == second_score:
        tied = [t for t, s in scores if s == top_score]
        if len(tied) > 1:
            opts = _team_picker_options(teams, scores, tied[0])
            questions.append(
                {
                    "id": "team",
                    "prompt": "Which team folder fits this note?",
                    "options": opts,
                    "suggested": tied[0],
                }
            )
            team_question_added = True
            ambiguous_team = True

    if "team" not in answers and top_score in {0, 1} and not fm.get("team") and not team_question_added:
        opts = _team_picker_options(teams, scores, team)
        questions.append(
            {
                "id": "team",
                "prompt": "Which team folder fits this note?",
                "options": opts,
                "suggested": team if team in opts else opts[0],
            }
        )

    if (
        "topic" not in answers
        and not fm.get("topic")
        and (
            (prose and (is_weak_topic(topic) or topic == "root"))
            or (is_weak_topic(topic) and topic != "root")
        )
    ):
        topic_scores = score_topics(f"{title}\n{body}")
        suggested = topic_scores[0][0] if topic_scores and topic_scores[0][1] > 0 else "releases" if release else "root"
        questions.append(
            {
                "id": "topic",
                "prompt": "Topic tag for this note (vault subfolder label)",
                "options": topic_picker_options(topic_scores, suggested),
                "suggested": suggested,
            }
        )

    weekly_score = sum(1 for p in _WEEKLY_HINTS if re.search(p, body, re.I))
    if (
        "template" not in answers
        and weekly_score > 0
        and team != "Weeklies"
        and template == "weekly"
    ):
        questions.append(
            {
                "id": "template",
                "prompt": "Use the weekly digest template?",
                "options": ["weekly", "mirror"],
                "suggested": "weekly",
            }
        )

    if (
        "title" not in answers
        and (title.lower() in {"untitled note", "document", "draft"} or looks_like_raw_sentence_title(title, prose=prose))
    ):
        suggested = derive_prose_title(body) or title[:56]
        questions.append(
            {
                "id": "title",
                "prompt": "Note title (shown in vault and filename)",
                "type": "text",
                "suggested": suggested if suggested not in {"Untitled note", "document", "draft"} else "",
            }
        )

    if answers.get("title"):
        title = answers["title"]
    if answers.get("topic"):
        topic = _slug_topic(answers["topic"])

    hints = _layout_hint(
        prose=prose,
        release=release,
        team=team,
        topic=topic,
        fm=fm,
        ambiguous_team=ambiguous_team,
    )
    hints.extend(memory_hints(f"{title}\n{body}")[:1])
    hints.extend(preference_hints(f"{title}\n{body}")[:1])

    ready = len(questions) == 0
    template = template if template in {"mirror", "weekly", "meeting", "reference", "clipping", "daily", "daily_journal"} else "mirror"
    filename = slug_filename(title)

    plan = {
        "title": title,
        "team": team,
        "topic": topic,
        "template": template,
        "body": body,
        "filename": filename,
        "vault_path": vault_destination(template, title=title, team=team, topic=topic),
        "prose": prose,
    }

    return {
        "ready": ready,
        "plan": plan,
        "questions": questions,
        "hints": hints,
        "confidence": {
            "team": "high" if top_score >= 2 and top_score > second_score else "low" if questions else "medium",
        },
    }
