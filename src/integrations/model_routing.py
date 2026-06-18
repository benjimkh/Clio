"""PM task → model routing table (barricade reference + audit validation).

Clio's user-facing runtime: Qwen 9B/14B (LM Studio) + budgeted Claude — not Cursor IDE.
See knowledge/clio/docs/models.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.config import get_settings


@dataclass(frozen=True)
class RouteModelSpec:
    route: str
    model: str
    tier: str
    notes: str


PM_ROUTE_MODELS: tuple[RouteModelSpec, ...] = (
    RouteModelSpec("codebase_features", "0 LLM", "tier-1", "Vault codebase scans"),
    RouteModelSpec("codebase_features_expanded", "0 LLM", "tier-1", "Vault codebase detail follow-up"),
    RouteModelSpec("codebase_topic", "0 LLM", "tier-1", "Vault topic follow-up after repo chat"),
    RouteModelSpec("teams_query", "0 LLM", "tier-1", "Teams index lookup"),
    RouteModelSpec("query_cache", "0 LLM", "tier-1", "Cached synth answers"),
    RouteModelSpec("consult_feature_bake", "Qwen 9B + retrieval", "tier-2", "Consult PRD draft"),
    RouteModelSpec("feature_bake", "Qwen 9B + retrieval", "tier-2", "CLI feature bake"),
    RouteModelSpec("consult_synth", "Qwen 9B + retrieval", "tier-2", "Consult strategy advisory"),
    RouteModelSpec("query_synth", "Qwen 9B + retrieval", "tier-2", "Ops vault synth"),
    RouteModelSpec("backend_repo_analyze", "Qwen 14B", "tier-2", "Clone code analysis"),
    RouteModelSpec("competitor-scan", "Claude (budget)", "tier-3", "Competitor vault rebuild"),
    RouteModelSpec("competitor_vault_claude", "Claude (budget)", "tier-3", "Competitor intel"),
    RouteModelSpec("filmnet_site_claude", "Claude (budget)", "tier-3", "Filmnet.ir site crawl"),
    RouteModelSpec("feature_clarify_claude", "Claude (budget)", "tier-3", "Feature clarify gate"),
    RouteModelSpec("athena_jira", "After Approvals", "tier-3", "Jira drafts — never direct POST"),
)


def route_spec(route: str) -> RouteModelSpec | None:
    key = (route or "").strip().lower()
    for spec in PM_ROUTE_MODELS:
        if spec.route.lower() == key:
            return spec
    if key.startswith("codebase_features"):
        return PM_ROUTE_MODELS[0]
    return None


def routing_table_rows() -> list[dict[str, str]]:
    return [
        {"route": s.route, "model": s.model, "tier": s.tier, "notes": s.notes}
        for s in PM_ROUTE_MODELS
    ]


def validate_route_model(route: str, model_id: str) -> list[str]:
    """
    Return warnings when an audit log model_id disagrees with the routing table.
    Used by health checks — not a hard runtime block.
    """
    spec = route_spec(route)
    if not spec or not model_id:
        return []

    settings = get_settings()
    mid = model_id.lower()
    route_l = route.lower()
    warnings: list[str] = []

    if spec.model == "0 LLM" and mid not in ("", "cache", "tier-1"):
        if "qwen" in mid or "claude" in mid:
            warnings.append(f"Route `{route}` is tier-1 (0 LLM) but model `{model_id}` was recorded.")

    if route_l == "backend_repo_analyze":
        expected = settings.clio_backend_analyze_model_id.lower()
        if expected not in mid and "14b" not in mid:
            warnings.append(
                f"Route `{route}` expects 14B (`{settings.clio_backend_analyze_model_id}`) but got `{model_id}`."
            )

    if route_l in {"consult_feature_bake", "feature_bake", "consult_synth", "query_synth"}:
        if "14b" in mid and "9b" not in mid:
            warnings.append(f"Route `{route}` expects Qwen 9B synth but 14B model `{model_id}` was recorded.")

    return warnings


def assert_pm_route_allowed(route: str, *, external_post: bool = False) -> None:
    """Barricade helper — Clio never POSTs Jira directly."""
    if external_post and route != "athena_jira":
        raise ValueError("External POST requires Athena Approvals route")
