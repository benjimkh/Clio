"""Tier-1 entity correction — detect, parse, store, propose vault patch (0 LLM)."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.cache_store import append_audit
from src.integrations.chat_session import load_session, save_session
from src.integrations.entity_overrides import upsert_override
from src.integrations.people_index import lookup_people, normalize_person_key

# Shared name token — Latin + Persian (incl. ZWNJ)
_NAME_TOKEN = r"[A-Za-z\u0600-\u06FF][\w\u200c\u200d\u0651\u067e\u0686\u0698\u06a9\u06af'\-]{1,}"
_NAME_PHRASE = rf"{_NAME_TOKEN}(?:\s+{_NAME_TOKEN}){{0,3}}"

# Correction context — English + Farsi (no trailing \b; breaks on Persian script)
_CORRECTION_HINT = re.compile(
    r"(?:"
    r"that'?s\s+wrong|that\s+is\s+wrong|incorrect|not\s+right|actually|correction|"
    r"i\s+mean|should\s+be|you\s+meant|wrong\s+name|you\s+got\s+it\s+wrong|"
    r"the\s+correct\s+name|fix\s+the\s+name|\bno\b|"
    r"اشتباه(?:ه|است)?|غلط(?:ه|است)?|درست\s*نیست|منظورم|اشتباه\s+کرد|"
    r"اسم\s+درست|فامیل\s+درست|درستش|نه\s*[،,]|بلکه|باید\s+"
    r")",
    re.I,
)

# (pattern, swap_groups, needs_hint) — swap: group1=wrong, group2=correct
_NAME_FIX_RULES: list[tuple[re.Pattern[str], bool, bool]] = [
    (
        re.compile(
            rf"(?:no,?\s*)?(?:it'?s|its)\s+({_NAME_PHRASE})\s*(?:[,—–-]\s*)?not\s+({_NAME_TOKEN})",
            re.I,
        ),
        False,
        False,
    ),
    (re.compile(rf"({_NAME_PHRASE})\s+not\s+({_NAME_TOKEN})", re.I), False, False),
    (re.compile(rf"({_NAME_PHRASE})\s+instead\s+of\s+({_NAME_TOKEN})", re.I), False, False),
    (
        re.compile(rf"not\s+({_NAME_TOKEN})\s*,?\s*(?:but|rather)\s+({_NAME_PHRASE})", re.I),
        True,
        False,
    ),
    (re.compile(rf"({_NAME_TOKEN})\s+است\s+نه\s+({_NAME_TOKEN})"), False, False),
    (re.compile(rf"(?:نه\s*[،,]?\s*)?({_NAME_PHRASE})\s+نه\s+({_NAME_TOKEN})"), False, False),
    (
        re.compile(rf"نه\s+({_NAME_TOKEN})\s*[،,]?\s*(?:بلکه|بلکه‌)\s*({_NAME_PHRASE})"),
        True,
        False,
    ),
    (
        re.compile(rf"(?:name\s+is|called|spelled)\s+({_NAME_PHRASE})", re.I),
        False,
        False,
    ),
    (
        re.compile(
            rf"(?:اسم(?:ش|ه)?|فامیل(?:یش|ش|ی)?|نام(?:ش|ه)?)\s+({_NAME_PHRASE})(?:\s+است)?"
        ),
        False,
        False,
    ),
    (re.compile(rf"درست(?:ش|ش)?\s+({_NAME_PHRASE})"), False, False),
    (
        re.compile(
            rf"(?:(?:the\s+)?correct\s+name\s+is|should\s+be|fix\s+the\s+name\s+to)\s+({_NAME_PHRASE})",
            re.I,
        ),
        False,
        True,
    ),
    (re.compile(rf"منظورم\s+(?:این(?:ه|ست)\s*که\s*)?({_NAME_PHRASE})"), False, True),
    (re.compile(rf"باید\s+({_NAME_PHRASE})\s+باش"), False, True),
]

_PATCH_CONFIRM_PATTERNS: list[re.Pattern[str]] = [
    re.compile(
        r"^\s*(?:yes,?\s*|please\s*)?"
        r"(?:patch|update|fix|apply|approve)\s+(?:the\s+)?(?:vault\s+)?(?:doc|document|vault|file|patch|it)\s*$",
        re.I,
    ),
    re.compile(
        r"^\s*(?:go\s+ahead(?:\s+and)?\s*)?(?:patch|fix|update)\s+(?:the\s+)?(?:doc|vault|file|it)\s*$",
        re.I,
    ),
    re.compile(r"^\s*go\s+ahead(?:\s+and)?\s*(?:patch|fix|update)\s*$", re.I),
    re.compile(
        r"^\s*(?:yes\s*,?\s*please|please\s*,?\s*yes|yes|yep|yeah|ok|okay|sure|please|go\s+ahead)\s*[,.]?\s*$",
        re.I,
    ),
    re.compile(
        r"^\s*(?:بله|آره|اره|باشه|باش|اوکی|اوکیه|تایید|حله|yes)?\s*[،,]?\s*"
        r"(?:(?:داک|سند|فایل|ولت|vault|doc|document)\s*(?:رو|را)?\s*)?"
        r"(?:درست|اصلاح|پچ|آپدیت|patch|fix|update|approve)\s*(?:کن|کنید|بزن|بده)?\s*$",
        re.I,
    ),
    re.compile(
        r"^\s*(?:(?:داک|سند|فایل|ولت)\s*(?:رو|را)?\s*)"
        r"(?:درست|اصلاح|پچ|آپدیت)\s*(?:کن|کنید|بزن|بده)?\s*$",
        re.I,
    ),
    re.compile(
        r"^\s*(?:بله|آره|اره|باشه|اوکی|تایید)\s*[،,]?\s*"
        r"(?:همین|اون)(?:\s+(?:رو|را))?\s*(?:بزن|کن|کنید)?\s*$",
        re.I,
    ),
    re.compile(r"^\s*(?:همین|اون)\s*(?:رو|را)?\s*(?:بزن|کن|کنید)?\s*$", re.I),
    re.compile(r"^\s*تایید(?:ش|شو)?\s*(?:کن|بزن)?\s*$", re.I),
    re.compile(r"^\s*(?:بله|آره|اره|باشه|اوکی|اوکیه|حله|تایید)\s*[،.]?\s*$", re.I),
]


def is_correction_message(message: str) -> bool:
    text = (message or "").strip()
    if not text or is_patch_confirmation(text):
        return False
    correct, _wrong, needs_hint = _match_name_fix(text)
    if not correct:
        return False
    if not needs_hint:
        return True
    return bool(_CORRECTION_HINT.search(text))


def is_patch_confirmation(message: str) -> bool:
    text = (message or "").strip()
    return any(pattern.match(text) for pattern in _PATCH_CONFIRM_PATTERNS)


def _clean_parsed_name(name: str) -> str:
    cleaned = (name or "").strip()
    if cleaned.endswith(" است"):
        cleaned = cleaned[: -len(" است")].strip()
    return cleaned


def _match_name_fix(message: str) -> tuple[str | None, str | None, bool]:
    """Return (correct_name, wrong_name, needs_hint)."""
    text = (message or "").strip()
    for pattern, swap, needs_hint in _NAME_FIX_RULES:
        m = pattern.search(text)
        if not m:
            continue
        if m.lastindex and m.lastindex >= 2:
            first = _clean_parsed_name(m.group(1))
            second = _clean_parsed_name(m.group(2))
            if swap:
                return second, first, needs_hint
            return first, second, needs_hint
        return _clean_parsed_name(m.group(1)), None, needs_hint
    return None, None, False


def _parse_name_fix(message: str) -> tuple[str | None, str | None]:
    correct, wrong, _needs_hint = _match_name_fix(message)
    return correct, wrong


def _resolve_entity_key(session: dict[str, Any], history: list[dict[str, str]] | None) -> str | None:
    entity = session.get("last_entity")
    if entity:
        return str(entity)
    route = str(session.get("last_query_route") or "")
    if not route.startswith(("hybrid_person", "person_")):
        return None
    if history:
        for turn in reversed(history):
            if turn.get("role") != "user":
                continue
            from src.integrations.entity_query import extract_person_name

            name = extract_person_name(str(turn.get("content") or ""))
            if name:
                return normalize_person_key(name)
    return None


def _build_full_name(current_name: str, new_part: str, wrong_part: str | None) -> str:
    new_part = new_part.strip()
    wrong_part = (wrong_part or "").strip()
    if not new_part:
        return current_name
    if " " in new_part or not wrong_part:
        if len(new_part.split()) == 1 and " " in current_name:
            tokens = current_name.split()
            if wrong_part and wrong_part.lower() in current_name.lower():
                return re.sub(re.escape(wrong_part), new_part, current_name, count=1, flags=re.I)
            tokens[-1] = new_part
            return " ".join(tokens)
        return new_part
    if wrong_part.lower() in current_name.lower():
        return re.sub(re.escape(wrong_part), new_part, current_name, count=1, flags=re.I)
    parts = current_name.split()
    if parts:
        parts[-1] = new_part
        return " ".join(parts)
    return new_part


def _find_vault_line(
    vault_path: str,
    *,
    wrong: str,
    right: str,
    line_hint: int | None = None,
) -> tuple[int, str, str] | None:
    from src.config import vault_root_path

    path = vault_root_path() / vault_path
    if not path.is_file():
        return None
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None

    def score_line(idx: int, raw: str) -> int:
        if wrong.lower() not in raw.lower():
            return -1
        if line_hint:
            return 1000 - abs(idx - line_hint)
        return 100

    best: tuple[int, str] | None = None
    best_score = -1
    for idx, raw in enumerate(lines, start=1):
        sc = score_line(idx, raw)
        if sc > best_score:
            best_score = sc
            best = (idx, raw)

    if not best:
        return None

    line_num, old_line = best
    new_line = _replacement_line(old_line, wrong, right)
    if new_line == old_line:
        return None
    return line_num, old_line, new_line


def _replacement_line(old_line: str, wrong: str, right: str) -> str:
    def repl(match: re.Match[str]) -> str:
        token = match.group(0)
        if token.isupper():
            return right.upper()
        if token[0].isupper():
            return right[:1].upper() + right[1:]
        return right

    return re.sub(re.escape(wrong), repl, old_line, count=1, flags=re.I)


def apply_entity_correction(
    message: str,
    *,
    session_id: str | None = None,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    sid, session = load_session(session_id)
    entity_key = _resolve_entity_key(session, history)
    if not entity_key:
        return {
            "ok": False,
            "session_id": sid,
            "reply": "Which person should I correct? Ask `who is <name>` first, then tell me the fix.",
        }

    new_part, wrong_part = _parse_name_fix(message)
    if not new_part:
        return {
            "ok": False,
            "session_id": sid,
            "reply": "I didn't catch the corrected name. Try:\n"
            "- `that's wrong — it's Mokhtarpour not Mokhtari`\n"
            "- `not Mokhtari but Mokhtarpour`\n"
            "- `اشتباهه، Mokhtarpour نه Mokhtari`\n"
            "- `نه Mokhtari بلکه Mokhtarpour`",
        }

    rows = lookup_people(entity_key)
    if not rows:
        return {
            "ok": False,
            "session_id": sid,
            "reply": f"I don't have `{entity_key}` in the people index yet — sync docs first.",
        }

    current = rows[0]
    current_name = str(current.get("name") or entity_key)
    wrong = wrong_part or ""
    if not wrong and " " not in new_part:
        parts = current_name.split()
        if len(parts) >= 2:
            wrong = parts[-1]

    corrected_name = _build_full_name(current_name, new_part, wrong or None)
    vault_path = str(current.get("vault_path") or session.get("last_vault_path") or "")
    line_hint = int(current.get("line") or 0) or None

    old_text = None
    new_text = None
    line_num = line_hint
    replace_token = new_part.split()[-1] if " " in new_part else new_part
    if vault_path and wrong:
        found = _find_vault_line(vault_path, wrong=wrong, right=replace_token, line_hint=line_hint)
        if found:
            line_num, old_text, new_text = found

    override = upsert_override(
        entity_key,
        name=corrected_name,
        corrects=wrong or None,
        vault_path=vault_path or None,
        line=line_num,
        old_text=old_text,
        new_text=new_text,
    )

    session.setdefault("corrections", {})[entity_key] = {
        "name": corrected_name,
        "corrects": wrong or None,
    }
    session["last_entity"] = entity_key

    approval_id = None
    if old_text and new_text and vault_path:
        from src.integrations.approvals import queue_vault_patch

        draft = queue_vault_patch(
            summary=f"Fix name in `{vault_path}`",
            vault_path=vault_path,
            line=line_num or 0,
            old_text=old_text,
            new_text=new_text,
            meta={"entity_key": entity_key, "name": corrected_name},
        )
        approval_id = draft.get("id")
        session["pending_patch_id"] = approval_id

    save_session(sid, session)
    append_audit(
        "entity_correction",
        entity_key=entity_key,
        name=corrected_name,
        approval_id=approval_id,
    )

    reply = (
        f"Got it — I'll use **{corrected_name}** from now on"
        + (f" (not {wrong})." if wrong else ".")
    )
    if approval_id and vault_path:
        reply += (
            f"\n\nI queued a vault patch for `{vault_path}` — open the **Approvals** tab to review, "
            f"or say **yes, patch the doc** / **بله** / **بله، داک رو درست کن** / **تاییدش کن**."
        )
    elif vault_path and not old_text:
        reply += f"\n\nI couldn't locate `{wrong}` in `{vault_path}` for an automatic patch."

    return {
        "ok": True,
        "session_id": sid,
        "reply": reply,
        "entity_key": entity_key,
        "override": override,
        "approval_id": approval_id,
        "corrected_name": corrected_name,
    }


def apply_patch_confirmation(*, session_id: str | None = None) -> dict[str, Any]:
    sid, session = load_session(session_id)
    draft_id = session.get("pending_patch_id")
    if not draft_id:
        return {
            "ok": False,
            "session_id": sid,
            "reply": "No pending vault patch in this session. Correct a name first, then confirm.",
        }

    from src.integrations.approvals import approve_draft

    try:
        result = approve_draft(str(draft_id))
    except ValueError as exc:
        return {"ok": False, "session_id": sid, "reply": str(exc)}

    session.pop("pending_patch_id", None)
    save_session(sid, session)
    append_audit("entity_patch_approved", draft_id=draft_id, vault_path=result.get("vault_path"))
    return {
        "ok": True,
        "session_id": sid,
        "reply": f"Applied vault patch to `{result.get('vault_path')}`. Sync will keep it until upstream is updated.",
        "result": result,
    }
