"""Auto-translate non-English markdown to English for Convert (Iris translation models)."""

from __future__ import annotations

import re
from typing import Any

from src.config import get_settings
from src.integrations.cache_store import append_audit
from src.integrations.lmstudio import LMStudioError, run_lmstudio
from src.integrations.lmstudio_translate import TranslateModelSpec, ensure_translate_model, translate_models_for_locale
from src.integrations.prompt_loader import load_prompt
from src.integrations.translate_locale import Locale, detect_translate_locale

_NON_LATIN_SCRIPTS = re.compile(
    r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF"  # Arabic / Persian
    r"\u0400-\u04FF"  # Cyrillic
    r"\u4e00-\u9fff"  # CJK
    r"\u3040-\u30ff"  # Japanese
    r"\uac00-\ud7af"  # Korean
    r"]"
)
_FENCE_RE = re.compile(r"^```(?:markdown|md)?\s*\n(.*)\n```\s*$", re.DOTALL | re.IGNORECASE)
_CODE_BLOCK = re.compile(r"```[\s\S]*?```")
_WORD = re.compile(r"\S+")
_HEADING = re.compile(r"^#+\s", re.MULTILINE)
_BULLET = re.compile(r"^[\-*]\s", re.MULTILINE)

_QWEN_SYSTEM = load_prompt("vault-convert-translate-system.md")
_QWEN_SYSTEM_STRICT = load_prompt("vault-convert-translate-system-strict.md")
_PERSIANMIND_SYSTEM = load_prompt("vault-convert-translate-persianmind.md")
_PERSIANMIND_SYSTEM_STRICT = load_prompt("vault-convert-translate-persianmind-strict.md")

_MAX_INPUT_CHARS = 16_000
_SHORT_DOC_WORDS = 500
_MIN_LATIN_RATIO = 0.55
_TRANSLATE_TEMPERATURE = 0.05
_SHORT_SOURCE_WORDS = 80


def contains_persian(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]", text or ""))


def needs_english_translation(text: str) -> bool:
    """True when pasted text is not primarily English."""
    raw = (text or "").strip()
    if not raw:
        return False
    if _NON_LATIN_SCRIPTS.search(raw):
        return True
    prose = _CODE_BLOCK.sub("", raw)
    prose = re.sub(r"`[^`]+`", "", prose)
    latin = len(re.findall(r"[A-Za-z]", prose))
    letters = _count_letters(prose)
    if letters == 0:
        return False
    return (latin / letters) < _MIN_LATIN_RATIO


def _count_letters(prose: str) -> int:
    return sum(1 for ch in prose if ch.isalpha())


def _word_count(text: str) -> int:
    return len(_WORD.findall(text or ""))


def _structure_counts(text: str) -> dict[str, int]:
    return {
        "headings": len(_HEADING.findall(text)),
        "bullets": len(_BULLET.findall(text)),
        "words": _word_count(text),
    }


def validate_translation(source: str, translated: str) -> tuple[bool, str]:
    """Reject hallucinated or inflated translations (0 LLM)."""
    src = (source or "").strip()
    out = (translated or "").strip()
    if not out:
        return False, "Empty translation"
    if out == src:
        return True, ""

    src_s = _structure_counts(src)
    out_s = _structure_counts(out)

    if needs_english_translation(out):
        return False, "Output is still non-English"

    if src_s["words"] <= _SHORT_SOURCE_WORDS:
        max_words = max(int(src_s["words"] * 2.5) + 8, src_s["words"] + 12)
        if out_s["words"] > max_words:
            return False, "Translation much longer than source — likely hallucination"

    if src_s["words"] < 120 and len(out) > len(src) * 3.5:
        return False, "Translation length diverges from source"

    if src_s["headings"] == 0 and out_s["headings"] > 0 and src_s["words"] < 60:
        return False, "Added headings not present in source"

    if src_s["bullets"] == 0 and out_s["bullets"] > 0 and src_s["words"] < 100:
        return False, "Added lists not present in source"

    if out_s["headings"] > src_s["headings"] + 2:
        return False, "Too many new headings"

    return True, ""


def _accept_translation(source: str, translated: str) -> tuple[bool, str]:
    """Quality gate — skipped when CLIO_TRANSLATE_TRUST_MODEL=true."""
    if get_settings().clio_translate_trust_model:
        out = (translated or "").strip()
        if not out:
            return False, "Empty translation"
        return True, ""
    return validate_translation(source, translated)


def _build_user_prompt(text: str, *, strict: bool = False) -> str:
    if get_settings().clio_translate_trust_model:
        return f"Translate the following to English. Preserve markdown structure.\n\n{text}"
    words = _word_count(text)
    if words <= _SHORT_SOURCE_WORDS or strict:
        return (
            "Translate to English literally. Same meaning, same brevity — "
            "do NOT expand, summarize into a longer doc, or invent details.\n\n"
            f"{text}"
        )
    return (
        "Translate to English. Preserve markdown structure and meaning exactly — "
        "do not add content.\n\n"
        f"{text}"
    )


def _build_iris_prompts(
    spec: TranslateModelSpec,
    locale: Locale,
    text: str,
    *,
    strict: bool = False,
) -> tuple[str, str]:
    body = text[:_MAX_INPUT_CHARS]
    if get_settings().clio_translate_trust_model:
        if spec.backend == "translategemma":
            if locale == "fa":
                src, src_code = "Persian", "fa"
            elif locale == "ar":
                src, src_code = "Arabic", "ar"
            else:
                src, src_code = "source language", "auto"
            user = f"Translate from {src} ({src_code}) into English (en):\n{body}"
            return "", user
        return _PERSIANMIND_SYSTEM, _build_user_prompt(body)
    if spec.backend == "translategemma":
        if locale == "fa":
            src, src_code = "Persian", "fa"
        elif locale == "ar":
            src, src_code = "Arabic", "ar"
        else:
            src, src_code = "source language", "auto"
        user = (
            f"Translate from {src} ({src_code}) into English (en). "
            "Preserve markdown structure and meaning exactly — do not add content:\n"
            f"{body}"
        )
        return "", user
    system = _PERSIANMIND_SYSTEM_STRICT if strict else _PERSIANMIND_SYSTEM
    return system, _build_user_prompt(body, strict=strict)


def _strip_model_fence(text: str) -> str:
    m = _FENCE_RE.match(text.strip())
    return m.group(1).strip() if m else text.strip()


def _max_tokens_for(text: str) -> int:
    settings = get_settings()
    return min(settings.lmstudio_max_tokens, max(512, _word_count(text) * 12))


def _run_translate(
    text: str,
    *,
    system: str,
    user: str,
    model: str,
    strict: bool = False,
) -> str:
    settings = get_settings()
    result = run_lmstudio(
        user,
        system=system,
        model=model,
        max_tokens=_max_tokens_for(text),
        timeout=settings.lmstudio_translate_timeout,
        max_prompt_chars=_MAX_INPUT_CHARS + 200,
        temperature=_TRANSLATE_TEMPERATURE,
        usage_agent="convert",
        usage_route="vault_convert_translate",
    )
    return _strip_model_fence(result.text)


def _try_iris_models(text: str, locale: Locale, *, strict: bool = False) -> tuple[str, str] | None:
    settings = get_settings()
    if not settings.iris_translate_enabled:
        return None

    last_detail = ""
    for spec in translate_models_for_locale(locale):
        loaded = ensure_translate_model(backend=spec.backend)
        if not loaded.get("ok"):
            last_detail = str(loaded.get("detail") or "model not ready")
            continue
        system, user = _build_iris_prompts(spec, locale, text, strict=strict)
        try:
            translated = _run_translate(
                text,
                system=system,
                user=user,
                model=spec.model_id,
                strict=strict,
            )
        except LMStudioError:
            continue
        ok, reason = _accept_translation(text, translated)
        if ok:
            append_audit(
                "vault_convert_translate",
                model=spec.model_id,
                backend=spec.source_tag,
                chars_in=len(text),
                chars_out=len(translated),
                strict=strict,
            )
            return translated, spec.model_id
        last_detail = reason

    if last_detail:
        append_audit("vault_convert_translate_iris_miss", locale=locale, detail=last_detail[:120])
    return None


def _try_qwen_fallback(text: str, *, strict: bool = False) -> tuple[str, str] | None:
    settings = get_settings()
    model = settings.lmstudio_model_14b
    system = _QWEN_SYSTEM if settings.clio_translate_trust_model else (
        _QWEN_SYSTEM_STRICT if strict else _QWEN_SYSTEM
    )
    try:
        translated = _run_translate(
            text,
            system=system,
            user=_build_user_prompt(text, strict=strict),
            model=model,
            strict=strict,
        )
    except LMStudioError:
        return None
    ok, _ = _accept_translation(text, translated)
    if not ok:
        return None
    append_audit(
        "vault_convert_translate",
        model=model,
        backend="llm_qwen_14b_fallback",
        chars_in=len(text),
        chars_out=len(translated),
        strict=strict,
    )
    return translated, model


def translate_if_needed(raw: str) -> dict[str, Any]:
    """Translate to English when needed; otherwise pass through."""
    text = (raw or "").strip()
    if not text:
        return {"text": "", "translated": False, "needed": False, "model": None}
    if not needs_english_translation(text):
        return {"text": text, "translated": False, "needed": False, "model": None}
    if len(text) > _MAX_INPUT_CHARS:
        raise LMStudioError(f"Document too long for local translate ({len(text)} chars; max {_MAX_INPUT_CHARS})")

    locale = detect_translate_locale(text)
    trust = get_settings().clio_translate_trust_model
    strict_first = False if trust else _word_count(text) <= _SHORT_SOURCE_WORDS
    attempts: list[tuple[bool, str | None]] = [(strict_first, None)]
    if not trust:
        attempts.append((True, None))

    last_error = "Translation quality check failed"
    last_model: str | None = None

    for strict, _ in attempts:
        hit = _try_iris_models(text, locale, strict=strict)
        if hit:
            translated, model = hit
            return {
                "text": translated,
                "translated": True,
                "needed": True,
                "model": model,
                "translation_failed": False,
            }
        last_model = get_settings().iris_translate_persianmind_id

        hit = _try_qwen_fallback(text, strict=strict)
        if hit:
            translated, model = hit
            return {
                "text": translated,
                "translated": True,
                "needed": True,
                "model": model,
                "translation_failed": False,
            }
        last_model = get_settings().lmstudio_model_14b
        last_error = "Translation quality check failed"

    append_audit(
        "vault_convert_translate_rejected",
        model=last_model or "unknown",
        chars_in=len(text),
        reason=last_error,
        locale=locale,
    )
    return {
        "text": text,
        "translated": False,
        "needed": True,
        "model": last_model,
        "translation_failed": True,
        "translation_error": last_error,
    }


def translate_document(raw: str) -> dict[str, Any]:
    """Backward-compatible API wrapper."""
    out = translate_if_needed(raw)
    return {
        "text": out["text"],
        "translated": out["translated"],
        "had_persian": contains_persian(raw),
        "needed": out.get("needed", False),
        "model": out.get("model"),
        "translation_failed": out.get("translation_failed", False),
        "translation_error": out.get("translation_error"),
    }
