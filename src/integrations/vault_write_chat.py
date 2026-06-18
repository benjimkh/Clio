"""Chat fast path: paste raw doc → vault-native Obsidian note (0 LLM)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from src.integrations.chat_types import FastChatResult
from src.integrations.vault_native import write_vault_native

_VAULT_CMD = re.compile(
    r"^\s*(?:/)?vault(?:\s*:\s*|\s+)(.+)$",
    re.I | re.S,
)
_CONVERT_INTENT = re.compile(
    r"\b(?:convert|turn|rewrite|format)\b.{0,40}\b(?:raw\s+)?(?:doc|document|note|markdown|text)\b"
    r".{0,40}\b(?:obsidian|vault)\b",
    re.I | re.S,
)
_META_KV = re.compile(r"(\w+)=([^\s]+)")
_FENCE = re.compile(r"```(?:markdown|md)?\s*\n([\s\S]*?)```", re.I)


@dataclass
class VaultWriteRequest:
    title: str
    body: str
    team: str = "General"
    topic: str = "root"
    template: str = "mirror"


def _parse_meta_line(line: str) -> tuple[str, dict[str, str]]:
    """Parse `title=… team=…` or plain title string."""
    meta: dict[str, str] = {}
    for m in _META_KV.finditer(line):
        meta[m.group(1).lower()] = m.group(2).strip()
    if meta.get("title"):
        return meta["title"], meta
    # Plain title unless whole line looks like key=value only
    if "=" in line and not meta.get("title"):
        parts = [p.strip() for p in line.split() if "=" not in p]
        title = " ".join(parts) if parts else "Untitled note"
    else:
        title = line.strip() or "Untitled note"
    return title, meta


def _extract_title_from_body(body: str) -> tuple[str, str]:
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip(), body
    first = body.split("\n", 1)[0].strip()[:80]
    return first or "Untitled note", body


def parse_vault_write_message(message: str) -> VaultWriteRequest | None:
    text = (message or "").strip()
    if not text:
        return None

    m = _VAULT_CMD.match(text)
    convert = False
    if m:
        header_block = m.group(1)
    elif _CONVERT_INTENT.search(text):
        convert = True
        header_block = ""
    else:
        return None

    # Split header / body
    if m:
        parts = header_block.split("\n", 1)
        meta_line = parts[0].strip()
        rest = parts[1] if len(parts) > 1 else ""
    else:
        meta_line = ""
        rest = text

    fence = _FENCE.search(rest or text)
    if fence:
        body = fence.group(1).strip()
    else:
        body = rest.strip()
        if convert and not body:
            # Body after first paragraph / intent line
            lines = text.splitlines()
            body = "\n".join(lines[1:]).strip()

    if not body and not convert:
        return None
    if convert and len(body) < 20 and not body.lstrip().startswith("#"):
        return None

    title, meta = _parse_meta_line(meta_line) if meta_line else ("", {})
    if not title:
        title, body = _extract_title_from_body(body)

    team = meta.get("team") or "General"
    topic = meta.get("topic") or "root"
    template = meta.get("template") or ("weekly" if team.lower() == "weeklies" else "mirror")

    return VaultWriteRequest(
        title=title,
        body=body,
        team=team,
        topic=topic,
        template=template,
    )


def try_handle_vault_write_chat(message: str) -> FastChatResult | None:
    req = parse_vault_write_message(message)
    if not req:
        return None
    try:
        result = write_vault_native(
            title=req.title,
            body=req.body,
            team=req.team,
            topic=req.topic,
            template=req.template,
        )
    except ValueError as exc:
        return FastChatResult(reply=str(exc), agent="vault", route="error")
    except OSError as exc:
        return FastChatResult(reply=f"Could not write vault note: {exc}", agent="vault", route="error")

    vp = result["vault_path"]
    graphify_note = ""
    if result.get("graphify") == "ok":
        graphify_note = "\n- **Graph:** refreshed"
    elif result.get("graphify_error"):
        graphify_note = f"\n- **Graph:** update skipped ({result['graphify_error']})"

    return FastChatResult(
        reply=(
            f"**Wrote vault note** — `{vp}`\n\n"
            f"- **Title:** {result['title']}\n"
            f"- **Team / topic:** {result['team']} / {result['topic']}\n"
            f"- **Template:** {result['template']}{graphify_note}\n\n"
            "Open **Vault** tab to read it, or `./run.sh open-vault` in Obsidian."
        ),
        agent="vault",
        route="vault_write",
    )
