"""Persian STT post-corrections — homophones, dates, Filmnet vocab (tier-1, no LLM).

Extend fixes:
  1. Edit this file (built-in rule groups below)
  2. Add lines to knowledge/prompts/transcribe-fa-normalize-extra.txt (regex|replacement)
  3. Override via .env:
     CLIO_TRANSCRIBE_HOTWORDS / CLIO_TRANSCRIBE_INITIAL_PROMPT  (Whisper bias)
     CLIO_TRANSCRIBE_NORMALIZE_EXTRA  (inline extra regex rules)
     CLIO_TRANSCRIBE_NORMALIZE_RULES  (path to extra rules file)
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from src.config import PROJECT_ROOT, get_settings

PROMPTS_DIR = PROJECT_ROOT / "knowledge" / "prompts"
EXTRA_RULES_FILE = PROMPTS_DIR / "transcribe-fa-normalize-extra.txt"

# Persian day ordinals (1–31) + Arabic digits — used before month names in speech.
_ORDINAL_DAY = (
    r"(?P<day>"
    r"سی(?:\s*و\s*)?(?:یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه)|"
    r"بیست(?:\s*و\s*)?(?:یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه)?|"
    r"سیزده|چهارده|پانزده|شانزده|هفده|هجده|نوزده|"
    r"یازده|دوازده|"
    r"اول|یکم|یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه|ده|"
    r"\d{1,2}"
    r")"
)

# Strip spoken ordinal suffix (یازدهم → یازده) before month/date fixes.
_ORDINAL_WORD = (
    r"یازده|دوازده|سیزده|چهارده|پانزده|شانزده|هفده|هجده|نوزده|"
    r"بیست(?:\s*و\s*(?:یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه))?|"
    r"سی(?:\s*و\s*)?(?:یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه)?|"
    r"اول|یکم|یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه|ده|[۰-۹0-9]{1,2}"
)
_ORDINAL_SUFFIX_FIXES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(rf"\b({_ORDINAL_WORD})م\b"), r"\1"),
)

# Colloquial June (جون) misheard — never match جمعه (Friday).
_DAY_JUNE_FIXES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+جمع\b"), r"\g<day> جون"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+جم\b"), r"\g<day> جون"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+ژوم\b"), r"\g<day> جون"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+جوون\b"), r"\g<day> جون"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+ژون\b"), r"\g<day> جون"),
)

# Other months: ordinal + common STT slip.
_DAY_MONTH_FIXES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+ماه\b(?=\s+(?:برای|ریلیز|نسخه|ورژن|hotfix|هاتفیکس|امروز|فردا))"), r"\g<day> مه"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+می\b(?=\s+(?:برای|ریلیز|نسخه|ورژن|hotfix|هاتفیکس|امروز|فردا))"), r"\g<day> مه"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+مارچ\b"), r"\g<day> مارس"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+مراس\b"), r"\g<day> مارس"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+اپریل\b"), r"\g<day> آوریل"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+آوریل\b"), r"\g<day> آوریل"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+جولی\b"), r"\g<day> جولای"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+ژولای\b"), r"\g<day> جولای"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+آوقست\b"), r"\g<day> آگوست"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+آگست\b"), r"\g<day> آگوست"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+سپتمبر\b"), r"\g<day> سپتامبر"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+اکت\b"), r"\g<day> اکتبر"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+اکتبر\b"), r"\g<day> اکتبر"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+نوام\b"), r"\g<day> نوامبر"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+نوامبر\b"), r"\g<day> نوامبر"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+دسام\b"), r"\g<day> دسامبر"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+دسامبر\b"), r"\g<day> دسامبر"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+ژانوی\b"), r"\g<day> ژانویه"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+ژانویه\b"), r"\g<day> ژانویه"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+فرویه\b"), r"\g<day> فوریه"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+فوریه\b"), r"\g<day> فوریه"),
    (re.compile(rf"(?<![\w\u0600-\u06FF]){_ORDINAL_DAY}\s+ژوئن\b"), r"\g<day> ژوئن"),
)

# Standalone month spelling (mid-sentence slips).
_MONTH_SPELLING: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bژون\b"), "ژوئن"),
    (re.compile(r"\bجوون\b"), "جون"),
    (re.compile(r"\bژوم\b"), "ژوئن"),
    (re.compile(r"\bمارچ\b"), "مارس"),
    (re.compile(r"\bمراس\b"), "مارس"),
    (re.compile(r"\bاپریل\b"), "آوریل"),
    (re.compile(r"\bجولی\b"), "جولای"),
    (re.compile(r"\bژولای\b"), "جولای"),
    (re.compile(r"\bآوقست\b"), "آگوست"),
    (re.compile(r"\bآگست\b"), "آگوست"),
    (re.compile(r"\bسپتمبر\b"), "سپتامبر"),
    (re.compile(r"\bفرویه\b"), "فوریه"),
    (re.compile(r"\bژانوی\b"), "ژانویه"),
    (re.compile(r"\bاکت\b(?=\s|$)"), "اکتبر"),
    (re.compile(r"\bنوام\b(?=\s|$)"), "نوامبر"),
    (re.compile(r"\bدسام\b(?=\s|$)"), "دسامبر"),
)

# Release / product vocabulary (Filmnet voice memos + daily journal).
_VOCAB_FIXES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bهات\s*فیک?s\b", re.IGNORECASE), "هاتفیکس"),
    (re.compile(r"\bهات\s*فیکس\b", re.IGNORECASE), "هاتفیکس"),
    (re.compile(r"\bhot\s*fix\b", re.IGNORECASE), "hotfix"),
    (re.compile(r"\bریلی[سزش]\b"), "ریلیز"),
    (re.compile(r"\bریلیس\b"), "ریلیز"),
    (re.compile(r"\bریل[يی]ز\b"), "ریلیز"),
    (re.compile(r"\brelease\b", re.IGNORECASE), "release"),
    (re.compile(r"\bور[ژج]ن\b"), "ورژن"),
    (re.compile(r"\bنسخ[eh]\b"), "نسخه"),
    (re.compile(r"\bاپ\s*تی\s*وی\b", re.IGNORECASE), "اپ تیوی"),
    (re.compile(r"(?<!اپ )تی\s*وی\b", re.IGNORECASE), "TV"),
    (re.compile(r"\bآی\s*او\s*اس\b", re.IGNORECASE), "iOS"),
    (re.compile(r"\bآیوس\b", re.IGNORECASE), "iOS"),
    (re.compile(r"\bاندرو[يی]د\b"), "Android"),
    (re.compile(r"\bFilmnet\b", re.IGNORECASE), "Filmnet"),
    (re.compile(r"\bفیلم\s*نت\b", re.IGNORECASE), "Filmnet"),
    (re.compile(r"\bکی\s*ام\s*پی\b", re.IGNORECASE), "KMP"),
    (re.compile(r"\bKMP\b", re.IGNORECASE), "KMP"),
    (re.compile(r"\bدی\s*پلوی\b", re.IGNORECASE), "deploy"),
    (re.compile(r"\bدیپلوی\b", re.IGNORECASE), "deploy"),
    (re.compile(r"\bdeploy\b", re.IGNORECASE), "deploy"),
    (re.compile(r"\bاستند\s*آپ\b", re.IGNORECASE), "standup"),
    (re.compile(r"\bstand\s*up\b", re.IGNORECASE), "standup"),
    (re.compile(r"\bبیلد\b", re.IGNORECASE), "build"),
    (re.compile(r"\bbuild\b", re.IGNORECASE), "build"),
    (re.compile(r"\bپلیر\b", re.IGNORECASE), "player"),
    (re.compile(r"\bplayer\b", re.IGNORECASE), "player"),
    (re.compile(r"\bجورنال\b", re.IGNORECASE), "journal"),
    (re.compile(r"\bdaily\b", re.IGNORECASE), "daily"),
)

# Version phrasing (conservative — common release-memo slips).
_VERSION_FIXES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bیک\s+هیود(?:ه)?\s+یک\b"), "1.14.1"),
    (re.compile(r"\bیک\s+هیو\s*ده\s+یک\b"), "1.14.1"),
    (re.compile(r"\bورژن\s+مون\s+شد\b"), "ورژن ما شد"),
    (re.compile(r"\bنسخه\s+مون\s+شد\b"), "نسخه ما شد"),
    (
        re.compile(
            r"\b(?P<major>یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه|ده|\d+)\s+نقطه\s+"
            r"(?P<minor>چهارده|پانزده|شانزده|هفده|هجده|نوزده|بیست|\d+)\s+"
            r"(?!نقطه)(?P<patch>یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه|ده|\d+)\b"
        ),
        r"\g<major> نقطه \g<minor> نقطه \g<patch>",
    ),
)

# Spoken Persian number words in semver-ish clips (conservative).
_SEMVER_WORDS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bیک\s+نقطه\s+چهارده\s+نقطه\s+دو\b"), "1.14.2"),
    (re.compile(r"\bیک\s+نقطه\s+چهارده\s+نقطه\s+یک\b"), "1.14.1"),
    (re.compile(r"\bیک\s+نقطه\s+چهارده\s+دو\b"), "1.14.2"),
    (re.compile(r"\bیک\s+و\s+چهارده\s+و\s+دو\b"), "1.14.2"),
    (re.compile(r"\bیک\s+،\s*چهارده\s+،\s*دو\b"), "1.14.2"),
    (re.compile(r"\bدو\s+نقطه\s+صفر\s+نقطه\s+یک\b"), "2.0.1"),
    (re.compile(r"\bسه\s+نقطه\s+دو\s+نقطه\s+یک\b"), "3.2.1"),
)

# Common function-word spacing slips after STT.
_SPACING_FIXES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bبرای\s+آیوس\b", re.IGNORECASE), "برای iOS"),
    (re.compile(r"\bبرای\s+اندروید\b"), "برای Android"),
)


def _read_rules_file(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8")


def parse_extra_normalize_rules(raw: str) -> tuple[tuple[re.Pattern[str], str], ...]:
    """Parse `regex|replacement` lines ( # comments allowed)."""
    rules: list[tuple[re.Pattern[str], str]] = []
    for line in (raw or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "|" not in line:
            continue
        pattern, repl = line.split("|", 1)
        pattern = pattern.strip()
        repl = repl.strip()
        if not pattern:
            continue
        try:
            rules.append((re.compile(pattern), repl))
        except re.error:
            continue
    return tuple(rules)


@lru_cache
def extra_normalize_rules() -> tuple[tuple[re.Pattern[str], str], ...]:
    settings = get_settings()
    inline = settings.clio_transcribe_normalize_extra.strip()
    if inline:
        return parse_extra_normalize_rules(inline)

    rules_path = settings.clio_transcribe_normalize_rules.strip()
    path = Path(rules_path).expanduser() if rules_path else EXTRA_RULES_FILE
    return parse_extra_normalize_rules(_read_rules_file(path))


def _apply_rules(text: str, rules: tuple[tuple[re.Pattern[str], str], ...]) -> str:
    out = text
    for pattern, repl in rules:
        out = pattern.sub(repl, out)
    return out


def normalize_transcribe_text(text: str) -> str:
    """Fix common Persian STT homophones without an LLM."""
    out = (text or "").strip()
    if not out:
        return out

    for rules in (
        _ORDINAL_SUFFIX_FIXES,
        _DAY_JUNE_FIXES,
        _DAY_MONTH_FIXES,
        _MONTH_SPELLING,
        _VOCAB_FIXES,
        _VERSION_FIXES,
        _SEMVER_WORDS,
        _SPACING_FIXES,
        extra_normalize_rules(),
    ):
        out = _apply_rules(out, rules)

    out = re.sub(r"[ \t]{2,}", " ", out)
    return out.strip()
