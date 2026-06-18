"""Graphify CLI bridge — incremental update + budget-capped query."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any, Callable

from forge_graphify_bridge.cli import GraphifyCliError, resolve_graphify_bin
from forge_graphify_bridge.stats import counts_from_graph, graph_stats

AuditFn = Callable[..., None]


def is_graph_available(graph_path: Path) -> bool:
    return graph_path.is_file()


def graphify_update(
    corpus: Path,
    *,
    project_root: Path,
    graph_path: Path,
    on_audit: AuditFn | None = None,
    update_timeout: int = 600,
    cluster_timeout: int = 120,
) -> dict[str, Any]:
    """Run graphify update + cluster-only on corpus. Never raises on cluster warning."""
    if not corpus.is_dir():
        raise GraphifyCliError(f"Corpus missing: {corpus}")

    graphify_bin = resolve_graphify_bin(project_root=project_root)
    cmd = [graphify_bin, "update", str(corpus), "--no-cluster"]
    proc = subprocess.run(
        cmd, cwd=str(project_root), capture_output=True, text=True, timeout=update_timeout
    )
    if proc.returncode != 0:
        raise GraphifyCliError(proc.stderr.strip() or proc.stdout.strip() or "graphify update failed")

    cluster = subprocess.run(
        [graphify_bin, "cluster-only", str(corpus), "--no-viz"],
        cwd=str(project_root),
        capture_output=True,
        text=True,
        timeout=cluster_timeout,
    )

    result: dict[str, Any] = {
        "status": "ok" if graph_path.is_file() else "no_graph",
        "corpus": str(corpus),
        "graph": str(graph_path),
    }
    if result["status"] == "ok":
        nodes, edges, communities = counts_from_graph(graph_path)
        result.update(nodes=nodes, edges=edges, communities=communities)
    else:
        result.update(**graph_stats(graph_path))

    if on_audit:
        on_audit("graphify_update", corpus=str(corpus), status=result["status"])
    if cluster.returncode != 0:
        result["cluster_warning"] = (cluster.stderr or cluster.stdout or "")[:200]
    return result


def graphify_query(
    question: str,
    *,
    graph_path: Path,
    project_root: Path | None = None,
    budget: int = 1500,
    query_timeout: int = 120,
    on_audit: AuditFn | None = None,
    missing_graph_hint: str = "Graph not built — run graphify update first",
) -> str:
    """Budget-capped graphify query. Returns user-facing text."""
    if not is_graph_available(graph_path):
        return f"({missing_graph_hint})"
    try:
        graphify_bin = resolve_graphify_bin(project_root=project_root)
    except GraphifyCliError as exc:
        return f"({exc})"

    cmd = [
        graphify_bin,
        "query",
        question,
        "--budget",
        str(budget),
        "--graph",
        str(graph_path),
    ]
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(project_root) if project_root else None,
            capture_output=True,
            text=True,
            timeout=query_timeout,
        )
    except subprocess.TimeoutExpired:
        return "(graphify query timed out)"
    except FileNotFoundError:
        return "(graphify CLI not found)"

    if proc.returncode != 0:
        return proc.stderr.strip() or proc.stdout.strip() or "(graphify query failed)"
    if on_audit:
        on_audit("graphify_query", question=question[:120], budget=budget)
    return proc.stdout.strip()
