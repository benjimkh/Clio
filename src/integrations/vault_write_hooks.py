"""Post-write hooks — async graphify refresh after vault-native notes."""

from __future__ import annotations

from typing import Any

from src.integrations.graphify_jobs import enqueue_graphify_after_write


def run_post_vault_write_hooks(
    result: dict[str, Any],
    *,
    source: str = "dashboard",
    graphify: bool = True,
) -> dict[str, Any]:
    """Refresh graphify corpus after a vault-native write (async by default)."""
    out: dict[str, Any] = {"vault_path": result.get("vault_path")}
    if not graphify:
        out["graphify"] = "skipped"
        return out

    hook = enqueue_graphify_after_write(
        vault_path=str(result.get("vault_path") or ""),
        source=source,
    )
    out.update(hook)
    return out
