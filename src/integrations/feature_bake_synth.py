"""Feature bake synthesis — prefer Claude when configured."""

from __future__ import annotations

from src.config import get_settings
from src.integrations.business_map_builder import _run_synth
from src.integrations.claude_code import ClaudeCodeError, run_claude


def synthesize_feature_bake(
    prompt: str,
    system: str,
    *,
    backend: str,
    route: str,
    max_tokens: int,
    max_prompt_chars: int,
    timeout: float,
) -> str:
    settings = get_settings()
    if settings.clio_feature_bake_claude:
        message = f"{system}\n\n---\n\n{prompt[:max_prompt_chars]}"
        try:
            return run_claude(
                message,
                max_budget_usd=settings.clio_feature_bake_budget_usd,
                timeout=max(timeout, settings.clio_feature_bake_claude_timeout_sec),
                usage_agent="business",
                usage_route=route,
            )
        except ClaudeCodeError:
            pass
    return _run_synth(
        prompt,
        system,
        backend=backend,
        route=route,
        max_tokens=max_tokens,
        max_prompt_chars=max_prompt_chars,
        timeout=timeout,
    )
