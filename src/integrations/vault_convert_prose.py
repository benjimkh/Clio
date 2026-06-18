"""Prose / voice-memo layout — titles, topics, filenames without LLM."""

from __future__ import annotations

import re

_H1 = re.compile(r"^#\s+(.+)$", re.MULTILINE)
_H2 = re.compile(r"^##\s", re.MULTILINE)
_SEMVER = re.compile(r"\b(v?\d+\.\d+(?:\.\d+)?(?:-[a-z0-9.]+)?)\b", re.I)
_VERSION_WORDS = re.compile(
    r"\b(?:version|release|ver\.?|نسخه|ورژن|ریلیز)\s*(?:[:#]?\s*)?(v?\d+\.\d+(?:\.\d+)?)\b",
    re.I,
)
_GREETING = frozenset(
    {
        "hello",
        "hi",
        "hey",
        "ok",
        "okay",
        "well",
        "today",
        "notes",
        "note",
        "draft",
        "document",
        "untitled",
        "سلام",
        "خوب",
        "امروز",
        "فردا",
    }
)
_WEAK_TOPICS = _GREETING | frozenset({"root", "general", "misc", "temp", "test"})

_PLATFORM_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("iOS", re.compile(r"\bios\b|\biphone\b|\bآی\s*او\s*اس\b|\bآیوس\b", re.I)),
    ("Android", re.compile(r"\bandroid\b|\bاندروید\b", re.I)),
    ("TV", re.compile(r"\btv\b|\bاپ\s*تی\s*وی\b|\bتی\s*وی\b|app\s*tv", re.I)),
    ("Web", re.compile(r"\bweb\b|\bfrontend\b|\breact\b", re.I)),
    ("KMP", re.compile(r"\bkmp\b|\bkotlin\s+multiplatform\b", re.I)),
)

_RELEASE_HINTS = re.compile(
    r"\b(?:release(?:d|s)?|hotfix|deploy(?:ed|ment)?|ship(?:ped|ping)?|"
    r"نسخه|ورژن|ریلیز|هاتفیکس|منتشر)\b",
    re.I,
)

_TOPIC_KEYWORDS: dict[str, list[str]] = {
    "releases": [
        r"\brelease\b",
        r"\bhotfix\b",
        r"\bversion\b",
        r"\bdeploy\b",
        r"ریلیز",
        r"نسخه",
        r"ورژن",
        r"هاتفیکس",
        r"\d+\.\d+\.\d+",
    ],
    "player": [r"\bplayer\b", r"\bkmp\b", r"\bplayback\b", r"پلیر", r"پخش"],
    "mobile": [r"\bmobile\b", r"موبایل"],
    "qa": [r"\bqa\b", r"\btest(?:ing|s)?\b", r"تست", r"آزمون"],
    "architecture": [r"\barchitecture\b", r"\badr\b", r"معماری"],
    "meetings": [r"\bmeeting\b", r"\bstandup\b", r"جلسه"],
}


def is_prose_paste(body: str, fm: dict[str, str] | None = None) -> bool:
    """Plain paragraph paste (typical voice memo) — no markdown structure."""
    if fm and (fm.get("title") or fm.get("team") or fm.get("topic")):
        return False
    text = (body or "").strip()
    if not text:
        return False
    if _H1.search(text) or _H2.search(text):
        return False
    if text.lstrip().startswith("---"):
        return False
    return True


def extract_version(text: str) -> str | None:
    for pattern in (_VERSION_WORDS, _SEMVER):
        m = pattern.search(text)
        if m:
            ver = (m.group(1) if m.lastindex else m.group(0)).lstrip("vV")
            if re.match(r"\d+\.\d+", ver):
                return ver
    return None


def extract_platforms(text: str) -> list[str]:
    found: list[str] = []
    for label, pattern in _PLATFORM_PATTERNS:
        if pattern.search(text):
            found.append(label)
    return found


def is_release_memo(text: str) -> bool:
    return bool(_RELEASE_HINTS.search(text) or extract_version(text))


def is_weak_topic(topic: str) -> bool:
    slug = (topic or "").strip().lower().replace("_", "-")
    return slug in _WEAK_TOPICS


def derive_prose_title(body: str) -> str | None:
    """Build a short professional title from spoken / prose paste."""
    text = " ".join((body or "").split())
    if not text:
        return None

    version = extract_version(text)
    platforms = extract_platforms(text)
    release = is_release_memo(text)

    if release or version:
        label = "Hotfix" if re.search(r"\bhotfix\b|هاتفیکس", text, re.I) else "Release"
        parts = [label]
        if version:
            parts.append(version)
        title = " ".join(parts)
        if platforms:
            title = f"{title} — {', '.join(platforms)}"
        return title[:72]

    # First sentence, trimmed at word boundary
    sentence = re.split(r"[.!?؟\n]", text, maxsplit=1)[0].strip()
    if len(sentence) > 56:
        cut = sentence[:56].rsplit(" ", 1)[0]
        sentence = cut or sentence[:56]
    if sentence.lower().split()[0] in _GREETING and len(sentence.split()) > 4:
        words = sentence.split()[1:]
        sentence = " ".join(words[:10])
    return sentence[:72] if sentence else None


def score_topics(text: str) -> list[tuple[str, int]]:
    lower = text.lower()
    scores: list[tuple[str, int]] = []
    for topic, patterns in _TOPIC_KEYWORDS.items():
        score = sum(1 for p in patterns if re.search(p, lower, re.I))
        scores.append((topic, score))
    scores.sort(key=lambda x: (-x[1], x[0]))
    return scores


def infer_topic_from_content(title: str, body: str, fm: dict[str, str]) -> tuple[str, str]:
    """
    Return (topic_slug, hint) — never use greeting words as topic.
    """
    if fm.get("topic"):
        return _slug_topic(fm["topic"]), "From frontmatter."

    path_hint = re.compile(r"(?:docs/|Filmnet/)([A-Za-z]+)/", re.I)
    for m in path_hint.finditer(body[:4000]):
        seg = m.group(1).lower()
        if seg not in {"docs", "filmnet", "development", "root"}:
            slug = _slug_topic(seg)
            return slug, f"Topic «{slug}» from path hint."

    blob = f"{title}\n{body}"
    scores = score_topics(blob)
    if scores and scores[0][1] > 0:
        return scores[0][0], f"Topic «{scores[0][0]}» from content keywords."

    return "root", ""


def topic_picker_options(scores: list[tuple[str, int]], suggested: str) -> list[str]:
    opts: list[str] = []
    if suggested:
        opts.append(suggested)
    for topic, score in scores:
        if score > 0 and topic not in opts:
            opts.append(topic)
    for fallback in ("releases", "player", "mobile", "architecture", "root"):
        if fallback not in opts:
            opts.append(fallback)
    return opts[:6]


def _slug_topic(value: str) -> str:
    s = value.strip().lower().replace(" ", "_")
    s = re.sub(r"[^a-z0-9_-]+", "_", s).strip("_")
    return (s[:48] or "root")


def looks_like_raw_sentence_title(title: str, *, prose: bool = False) -> bool:
    t = (title or "").strip()
    if not t or t.lower() in {"untitled note", "document", "draft"}:
        return True
    if len(t) > 64:
        return True
    if not prose:
        return False
    first = t.lower().split()[0] if t.split() else ""
    return first in {"hello", "hi", "hey", "ok", "okay", "well", "today", "سلام", "خوب", "امروز"}
