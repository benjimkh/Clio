"""Lightweight graph stats for dashboard — prefer graphify_status cache."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.config import graphify_graph_path
from src.integrations.cache_store import read_cache, write_cache
_CACHE: dict[str, Any] = {"mtime": 0.0, "stats": {}}


def _counts_from_graph(path: Path) -> tuple[int, int, int]:
    data = json.loads(path.read_text(encoding="utf-8"))
    nodes = data.get("nodes") or []
    links = data.get("links") or data.get("edges") or []
    communities = {
        n.get("community")
        for n in nodes
        if isinstance(n, dict) and n.get("community") is not None
    }
    return len(nodes), len(links), len(communities)


def persist_graph_counts_to_status() -> dict[str, Any]:
    """Refresh node/edge counts in graphify_status.json (after graphify update)."""
    path = graphify_graph_path()
    status = dict(read_cache("graphify_status.json") or {})
    if not path.is_file():
        status.update(nodes=0, edges=0, communities=0)
        write_cache("graphify_status.json", status)
        _CACHE.update({"mtime": 0.0, "stats": {}})
        return status
    try:
        nodes, edges, communities = _counts_from_graph(path)
        status.update(
            nodes=nodes,
            edges=edges,
            communities=communities,
            graph=str(path),
            status=status.get("status") or "ok",
        )
        write_cache("graphify_status.json", status)
        mtime = path.stat().st_mtime
        _CACHE.update(
            {
                "mtime": mtime,
                "stats": {
                    "available": True,
                    "status": status.get("status"),
                    "corpus": status.get("corpus"),
                    "graph": str(path),
                    "updated_at": status.get("updated_at"),
                    "nodes": nodes,
                    "edges": edges,
                    "communities": communities,
                },
            }
        )
    except (OSError, json.JSONDecodeError):
        pass
    return status


def get_graph_stats() -> dict[str, Any]:
    status = read_cache("graphify_status.json") or {}
    path = graphify_graph_path()
    mtime = path.stat().st_mtime if path.is_file() else 0.0
    if _CACHE["stats"] and _CACHE["mtime"] == mtime:
        cached = dict(_CACHE["stats"])
        cached["updated_at"] = status.get("updated_at") or cached.get("updated_at")
        return cached

    available = path.is_file()
    out: dict[str, Any] = {
        "available": available,
        "status": status.get("status") or ("ok" if available else "missing"),
        "corpus": status.get("corpus"),
        "graph": status.get("graph") or (str(path) if available else None),
        "updated_at": status.get("updated_at"),
        "nodes": int(status.get("nodes") or 0),
        "edges": int(status.get("edges") or 0),
        "communities": int(status.get("communities") or 0),
    }

    # One-time backfill when cache predates count fields
    if available and out["nodes"] == 0 and out["edges"] == 0:
        try:
            nodes, edges, communities = _counts_from_graph(path)
            out["nodes"] = nodes
            out["edges"] = edges
            out["communities"] = communities
            merged = {**status, **out, "graph": str(path), "status": out["status"]}
            write_cache("graphify_status.json", merged)
        except (OSError, json.JSONDecodeError):
            pass

    if available:
        out["available"] = True
        out["graph"] = str(path)

    _CACHE.update({"mtime": mtime, "stats": dict(out)})
    return out
