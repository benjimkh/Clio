"""LM Studio OpenAI-compatible API — local Qwen for Clio."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from src.config import get_settings


class LMStudioError(RuntimeError):
    pass


@dataclass
class LMStudioResult:
    text: str
    model: str
    usage: dict[str, int]


def _normalize_usage(raw: dict[str, Any] | None) -> dict[str, int]:
    usage = raw or {}
    prompt = int(usage.get("prompt_tokens") or 0)
    completion = int(usage.get("completion_tokens") or 0)
    total = int(usage.get("total_tokens") or 0)
    if not total:
        total = prompt + completion
    return {
        "prompt_tokens": prompt,
        "completion_tokens": completion,
        "total_tokens": total,
    }


def record_lmstudio_usage(
    result: LMStudioResult,
    *,
    agent: str,
    route: str = "",
    requested_model: str = "",
) -> None:
    if not result.usage.get("total_tokens"):
        return
    from src.integrations.cache_store import append_audit

    model_id = requested_model or result.model
    payload: dict[str, Any] = {
        "agent": agent,
        "route": route,
        "model": model_id,
        **result.usage,
    }
    served = str(result.model or "")
    if served and served != model_id:
        payload["served_model"] = served
    append_audit("lmstudio_usage", **payload)


def run_lmstudio(
    prompt: str,
    *,
    system: str = "",
    model: str | None = None,
    max_tokens: int | None = None,
    timeout: float = 120.0,
    max_prompt_chars: int = 16_000,
    temperature: float = 0.15,
    usage_agent: str | None = None,
    usage_route: str | None = None,
) -> LMStudioResult:
    settings = get_settings()
    model_name = model or settings.lmstudio_model_9b
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system[:4000]})
    messages.append({"role": "user", "content": prompt[:max_prompt_chars]})

    url = f"{settings.lmstudio_base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": model_name,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens or settings.lmstudio_max_tokens,
        "stream": False,
    }
    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(url, json=payload)
    except httpx.ConnectError as exc:
        raise LMStudioError(
            f"Cannot reach LM Studio at {settings.lmstudio_base_url}. Start LM Studio and load Qwen."
        ) from exc
    except httpx.TimeoutException as exc:
        raise LMStudioError(f"LM Studio timed out after {timeout}s") from exc

    if resp.status_code != 200:
        raise LMStudioError(f"LM Studio HTTP {resp.status_code}: {resp.text[:400]}")

    data = resp.json()
    try:
        text = data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise LMStudioError(f"Unexpected LM Studio response: {data!r}") from exc

    result = LMStudioResult(
        text=text,
        model=str(data.get("model") or model_name),
        usage=_normalize_usage(data.get("usage")),
    )
    if usage_agent:
        record_lmstudio_usage(
            result,
            agent=usage_agent,
            route=usage_route or "",
            requested_model=model_name,
        )
    return result


def lmstudio_is_available(*, timeout: float = 2.5) -> bool:
    """Quick health ping — used for auto synthesize backend selection."""
    settings = get_settings()
    url = f"{settings.lmstudio_base_url.rstrip('/')}/models"
    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.get(url)
        return resp.status_code == 200
    except (httpx.ConnectError, httpx.TimeoutException):
        return False
