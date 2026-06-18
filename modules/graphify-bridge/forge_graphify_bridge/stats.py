"""Lightweight graph.json stats — no NetworkX dependency."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def counts_from_graph(path: Path) -> tuple[int, int, int]:
    """Return (nodes, edges, communities) from graphify graph.json."""
    data = json.loads(path.read_text(encoding="utf-8"))
    nodes = data.get("nodes") or []
    links = data.get("links") or data.get("edges") or []
    communities = {
        n.get("community")
        for n in nodes
        if isinstance(n, dict) and n.get("community") is not None
    }
    return len(nodes), len(links), len(communities)


def graph_stats(graph_path: Path) -> dict[str, Any]:
    """Dashboard-friendly stats dict."""
    if not graph_path.is_file():
        return {
            "available": False,
            "status": "missing",
            "graph": None,
            "nodes": 0,
            "edges": 0,
            "communities": 0,
        }
    try:
        nodes, edges, communities = counts_from_graph(graph_path)
        return {
            "available": True,
            "status": "ok",
            "graph": str(graph_path),
            "nodes": nodes,
            "edges": edges,
            "communities": communities,
        }
    except (OSError, json.JSONDecodeError):
        return {
            "available": False,
            "status": "error",
            "graph": str(graph_path),
            "nodes": 0,
            "edges": 0,
            "communities": 0,
        }
