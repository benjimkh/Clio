"""Invoke Claude Code CLI (Pro subscription via local `claude` binary)."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.config import PROJECT_ROOT, get_settings


class ClaudeCodeError(RuntimeError):
    pass


@dataclass
class ClaudeResult:
    text: str
    model: str
    usage: dict[str, int | float]


def claude_available() -> bool:
    settings = get_settings()
    return Path(settings.claude_bin).is_file()


def _claude_model_label(model_id: str) -> str:
    aliases = {"sonnet": "Claude Sonnet", "opus": "Claude Opus", "haiku": "Claude Haiku"}
    if model_id in aliases:
        return aliases[model_id]
    lower = model_id.lower()
    if "sonnet" in lower:
        return "Claude Sonnet"
    if "opus" in lower:
        return "Claude Opus"
    if "haiku" in lower:
        return "Claude Haiku"
    return model_id[:24] or "Claude"


def _primary_model_id(data: dict[str, Any]) -> str:
    settings = get_settings()
    model_usage = data.get("modelUsage") or {}
    if isinstance(model_usage, dict) and model_usage:
        best_id = ""
        best_cost = -1.0
        for model_id, stats in model_usage.items():
            if not isinstance(stats, dict):
                continue
            cost = float(stats.get("costUSD") or 0)
            if cost >= best_cost:
                best_cost = cost
                best_id = str(model_id)
        if best_id:
            return best_id
    return settings.claude_model


def _normalize_claude_usage(data: dict[str, Any]) -> dict[str, int | float]:
    usage = data.get("usage") or {}
    input_tokens = int(usage.get("input_tokens") or 0)
    output_tokens = int(usage.get("output_tokens") or 0)
    cache_read = int(usage.get("cache_read_input_tokens") or 0)
    cache_create = int(usage.get("cache_creation_input_tokens") or 0)
    prompt_tokens = input_tokens + cache_read + cache_create
    completion_tokens = output_tokens
    total_tokens = prompt_tokens + completion_tokens
    cost_usd = round(float(data.get("total_cost_usd") or 0), 6)
    return {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "cost_usd": cost_usd,
    }


def parse_claude_json(stdout: str) -> ClaudeResult:
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise ClaudeCodeError(f"Claude returned invalid JSON: {stdout[:200]}") from exc
    if not isinstance(data, dict):
        raise ClaudeCodeError(f"Unexpected Claude JSON payload: {data!r}")
    if data.get("is_error"):
        err = data.get("result") or data.get("api_error_status") or "unknown error"
        raise ClaudeCodeError(f"Claude error: {err}")
    text = str(data.get("result") or "").strip()
    if not text:
        raise ClaudeCodeError("Claude returned empty result")
    model_id = _primary_model_id(data)
    return ClaudeResult(
        text=text,
        model=model_id,
        usage=_normalize_claude_usage(data),
    )


def record_claude_usage(
    result: ClaudeResult,
    *,
    agent: str,
    route: str = "",
) -> None:
    total_tokens = int(result.usage.get("total_tokens") or 0)
    cost_usd = float(result.usage.get("cost_usd") or 0)
    if not total_tokens and cost_usd <= 0:
        return
    from src.integrations.cache_store import append_audit

    append_audit(
        "claude_usage",
        agent=agent,
        route=route,
        model=result.model,
        prompt_tokens=int(result.usage.get("prompt_tokens") or 0),
        completion_tokens=int(result.usage.get("completion_tokens") or 0),
        total_tokens=total_tokens,
        cost_usd=cost_usd,
    )


def run_claude(
    prompt: str,
    *,
    system_append: str = "",
    cwd: Path | None = None,
    max_budget_usd: float | None = None,
    timeout: float = 600.0,
    usage_agent: str | None = None,
    usage_route: str = "",
) -> str:
    """Non-interactive Claude Code call (`claude -p`)."""
    settings = get_settings()
    cmd = [
        settings.claude_bin,
        "-p",
        "--output-format",
        "json",
        "--model",
        settings.claude_model,
    ]
    budget = max_budget_usd if max_budget_usd is not None else settings.claude_max_budget_usd
    if budget > 0:
        cmd.extend(["--max-budget-usd", str(budget)])
    if system_append:
        cmd.extend(["--append-system-prompt", system_append])
    cmd.append(prompt)

    workdir = cwd or PROJECT_ROOT
    try:
        proc = subprocess.run(
            cmd,
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as e:
        raise ClaudeCodeError(
            f"Claude CLI not found at {settings.claude_bin}. Install Claude Code or set CLAUDE_BIN."
        ) from e
    except subprocess.TimeoutExpired as e:
        raise ClaudeCodeError(f"Claude Code timed out after {int(timeout)}s") from e

    if proc.returncode != 0:
        raise ClaudeCodeError(
            f"claude exited {proc.returncode}: {proc.stderr.strip() or proc.stdout.strip()}"
        )
    result = parse_claude_json(proc.stdout)
    if usage_agent:
        record_claude_usage(result, agent=usage_agent, route=usage_route)
    return result.text
