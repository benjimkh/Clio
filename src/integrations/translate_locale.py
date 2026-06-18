"""Locale detection for vault convert translation (Iris fleet i18n rules)."""

from __future__ import annotations

import re
from typing import Literal

Locale = Literal["fa", "ar", "other"]

_ARABIC_SCRIPT = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")
_PERSIAN_MARKERS = re.compile(r"[پچژگکۀة]")
_RTL_MARKS = re.compile(r"[\u200c\u200f\u202a-\u202e]")

_HANDOFF_FA: tuple[str, ...] = (
    "می‌خواهم",
    "میخوام",
    "می خوام",
    "لطفا",
    "لطفاً",
    "برام",
    "برای من",
    "سند",
    "نیاز",
)

_HANDOFF_AR: tuple[str, ...] = (
    "أحتاج",
    "احتاج",
    "أريد",
    "اريد",
    "من فضلك",
    "وثيقة",
    "وثائق",
)


def normalize_message(text: str) -> str:
    return _RTL_MARKS.sub("", (text or "").strip())


def detect_translate_locale(text: str) -> Locale:
    """Persian first, then Arabic, else other (Cyrillic/CJK → TranslateGemma first)."""
    t = normalize_message(text)
    if not _ARABIC_SCRIPT.search(t):
        return "other"
    if any(m in t for m in _HANDOFF_AR):
        return "ar"
    if any(m in t for m in _HANDOFF_FA):
        return "fa"
    if _PERSIAN_MARKERS.search(t):
        return "fa"
    for marker in ("گ", "چ", "پ", "ژ", "ک", "فیچر", "لایو", "امروز"):
        if marker in t:
            return "fa"
    return "ar"
