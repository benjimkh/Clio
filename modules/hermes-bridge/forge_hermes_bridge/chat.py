"""Delegate chat to a Hermes profile CLI — single-turn or resumable session."""

from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from forge_hermes_bridge.cli import HermesCliError, resolve_hermes_bin

PROFILES_ROOT = Path.home() / ".hermes" / "profiles"
_SESSION_ID_RE = re.compile(r"^session_id:\s*(\S+)\s*$", re.M)


@dataclass
class HermesChatResult:
    reply: str
    agent: str = "hermes"
    route: str = "hermes"
    session_id: str | None = None
    usage: dict[str, int | str | float] | None = None


class HermesChatError(Exception):
    pass


def parse_session_id(text: str) -> str | None:
    """Extract ``session_id: …`` from Hermes CLI stdout/stderr."""
    match = _SESSION_ID_RE.search(text or "")
    return match.group(1) if match else None


def parse_hermes_chat_output(stdout: str) -> tuple[str | None, str]:
    """Split ``session_id: …`` line from the assistant reply body."""
    session_id = parse_session_id(stdout)
    body_lines: list[str] = []
    for line in (stdout or "").splitlines():
        stripped = line.strip()
        if _SESSION_ID_RE.match(stripped) and session_id:
            continue
        body_lines.append(line)
    reply = "\n".join(body_lines).strip()
    return session_id, reply


def hermes_profile_ready(profile_slug: str) -> bool:
    return (PROFILES_ROOT / profile_slug).is_dir()


def _resolve_cli(profile_slug: str, cli_env_var: str | None) -> str:
    """Profile slug CLI override, else direct ``hermes`` binary (not ``athena`` alias)."""
    env_key = (cli_env_var or f"{profile_slug.upper()}_HERMES_CLI").strip()
    explicit = os.environ.get(env_key, "").strip()
    if explicit and Path(explicit).is_file():
        return explicit
    try:
        return resolve_hermes_bin()
    except HermesCliError as exc:
        raise HermesChatError(str(exc)) from exc


def run_hermes_chat(
    profile_slug: str,
    message: str,
    *,
    cli_env_var: str | None = None,
    timeout: int = 600,
    resume_session_id: str | None = None,
    source: str = "tool",
) -> HermesChatResult:
    text = (message or "").strip()
    if not text:
        raise HermesChatError("Empty message")
    if not hermes_profile_ready(profile_slug):
        raise HermesChatError(f"Hermes profile missing: {PROFILES_ROOT / profile_slug}")

    cli = _resolve_cli(profile_slug, cli_env_var)
    cmd = [cli, "-p", profile_slug, "chat", "-q", text, "-Q"]
    if source:
        cmd.extend(["--source", source])
    if resume_session_id:
        cmd.extend(["--resume", resume_session_id])

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        env={**os.environ, "HERMES_PROFILE": profile_slug},
    )
    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()

    if proc.returncode != 0:
        detail = stderr or stdout or f"exit {proc.returncode}"
        raise HermesChatError(detail)

    if not stdout:
        raise HermesChatError("Hermes returned empty reply")

    session_id, reply = parse_hermes_chat_output(stdout)
    if not session_id:
        session_id = parse_session_id(stderr)

    if not reply:
        raise HermesChatError("Hermes returned empty reply")

    return HermesChatResult(reply=reply, session_id=session_id or resume_session_id)


def append_profile_memory(profile_slug: str, fact: str) -> Path:
    """Deterministic fallback — append a bullet to MEMORY.md (0 LLM)."""
    text = (fact or "").strip()
    if not text:
        raise ValueError("Empty fact")
    path = PROFILES_ROOT / profile_slug / "MEMORY.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.is_file():
        path.write_text("# Memory\n\n", encoding="utf-8")
    block = f"- {text}\n"
    existing = path.read_text(encoding="utf-8")
    if text in existing:
        return path
    with path.open("a", encoding="utf-8") as fh:
        fh.write(block)
    return path


def run_hermes_remember(
    profile_slug: str,
    fact: str,
    *,
    cli_env_var: str | None = None,
    timeout: int = 120,
) -> HermesChatResult:
    """Ask Hermes to persist a fact via memory tools; fallback to MEMORY.md append."""
    text = (fact or "").strip()
    if not text:
        raise HermesChatError("Empty fact")

    prompt = (
        "Store exactly one durable preference or workflow habit for future sessions. "
        "Use your memory tool (USER.md or MEMORY.md). "
        "Do not store Jira tickets or Sentry crash lists. "
        f"Fact to remember: {text}"
    )
    try:
        return run_hermes_chat(
            profile_slug,
            prompt,
            cli_env_var=cli_env_var,
            timeout=timeout,
            source="tool",
        )
    except (HermesChatError, subprocess.TimeoutExpired):
        append_profile_memory(profile_slug, text)
        return HermesChatResult(
            reply=f"Saved to MEMORY.md: {text}",
            agent="memory",
            route="fallback",
        )
