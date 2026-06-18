"""Parse graphify query output into structured results + subgraph for dashboard."""

from __future__ import annotations

import ast
import json
import re
from functools import lru_cache
from typing import Any

from src.config import graphify_graph_path
from src.integrations.cache_store import read_cache
from src.integrations.graphify_bridge import graphify_query
from src.integrations.query_router import route_query

_NODE_LINE = re.compile(
    r"^NODE\s+(.+?)\s+\[src=([^\s\]]+)\s+loc=(L\d+)\s+community=(\d+)\]\s*$"
)
_TRAVERSAL_LINE = re.compile(
    r"^Traversal:\s*(\w+)\s+depth=(\d+)\s*\|\s*Start:\s*(.+?)\s*\|\s*(\d+)\s+nodes found\s*$"
)

_GRAPH_CACHE: dict[str, Any] = {"mtime": 0.0, "nodes_by_key": {}, "nodes_by_id": {}, "links": []}


def parse_graphify_output(text: str) -> dict[str, Any]:
    """Parse raw graphify stdout into summary + node rows."""
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    summary: dict[str, Any] = {
        "algorithm": None,
        "depth": None,
        "starts": [],
        "node_count": 0,
    }
    nodes: list[dict[str, Any]] = []

    for line in lines:
        if line.startswith("warning:"):
            continue
        m_tr = _TRAVERSAL_LINE.match(line)
        if m_tr:
            summary["algorithm"] = m_tr.group(1)
            summary["depth"] = int(m_tr.group(2))
            try:
                summary["starts"] = list(ast.literal_eval(m_tr.group(3)))
            except (SyntaxError, ValueError):
                summary["starts"] = [m_tr.group(3)]
            summary["node_count"] = int(m_tr.group(4))
            continue
        m_node = _NODE_LINE.match(line)
        if m_node:
            nodes.append(
                {
                    "label": m_node.group(1),
                    "source_file": m_node.group(2),
                    "location": m_node.group(3),
                    "community": int(m_node.group(4)),
                }
            )

    return {"summary": summary, "nodes": nodes}


@lru_cache(maxsize=1)
def _vault_index() -> dict[str, str]:
    """Map graph source_file paths → vault_path (Filmnet/Team/...)."""
    manifest = read_cache("doc_manifest.json") or {}
    files = manifest.get("files") or {}
    index: dict[str, str] = {}
    for meta in files.values():
        if not isinstance(meta, dict):
            continue
        vault_path = str(meta.get("vault_path") or "").replace("\\", "/")
        if not vault_path:
            continue
        index[vault_path] = vault_path
        parts = vault_path.split("/")
        if len(parts) > 1 and parts[0] == "Filmnet":
            graph_src = "/".join(parts[1:])
            index[graph_src] = vault_path
    return index


def source_file_to_vault(source_file: str) -> str:
    key = source_file.replace("\\", "/").lstrip("/")
    return _vault_index().get(key) or f"Filmnet/{key}"


def _node_key(label: str, source_file: str, location: str) -> str:
    return f"{source_file}\0{location}\0{label}"


def _load_graph_index() -> None:
    path = graphify_graph_path()
    mtime = path.stat().st_mtime if path.is_file() else 0.0
    if _GRAPH_CACHE["mtime"] == mtime and _GRAPH_CACHE["nodes_by_id"]:
        return
    _GRAPH_CACHE.update(
        {
            "mtime": mtime,
            "nodes_by_key": {},
            "nodes_by_id": {},
            "links": [],
        }
    )
    if not path.is_file():
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return

    nodes_by_key: dict[str, dict[str, Any]] = {}
    nodes_by_id: dict[str, dict[str, Any]] = {}
    for raw in data.get("nodes") or []:
        if not isinstance(raw, dict):
            continue
        node_id = str(raw.get("id") or "")
        if not node_id:
            continue
        nodes_by_id[node_id] = raw
        label = str(raw.get("label") or "")
        source_file = str(raw.get("source_file") or "")
        location = str(raw.get("source_location") or "")
        nodes_by_key[_node_key(label, source_file, location)] = raw

    links = data.get("links") or data.get("edges") or []
    _GRAPH_CACHE.update(
        {
            "mtime": mtime,
            "nodes_by_key": nodes_by_key,
            "nodes_by_id": nodes_by_id,
            "links": links if isinstance(links, list) else [],
        }
    )


def _group_documents(nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_file: dict[str, dict[str, Any]] = {}
    for row in nodes:
        src = row["source_file"]
        bucket = by_file.setdefault(
            src,
            {
                "source_file": src,
                "vault_path": row.get("vault_path") or source_file_to_vault(src),
                "sections": [],
            },
        )
        bucket["sections"].append(
            {
                "label": row["label"],
                "location": row["location"],
                "community": row.get("community"),
                "graph_id": row.get("graph_id"),
            }
        )
    docs = list(by_file.values())
    for doc in docs:
        doc["sections"].sort(key=lambda s: int(str(s["location"]).lstrip("L") or 0))
    docs.sort(key=lambda d: (-len(d["sections"]), d["source_file"]))
    return docs


def enrich_query_result(raw: str) -> dict[str, Any]:
    """Turn graphify stdout into dashboard-friendly JSON."""
    parsed = parse_graphify_output(raw)
    query_nodes = parsed["nodes"]
    _load_graph_index()

    viz_nodes: list[dict[str, Any]] = []
    matched_ids: set[str] = set()
    for row in query_nodes:
        vault_path = source_file_to_vault(row["source_file"])
        row["vault_path"] = vault_path
        graph_node = _GRAPH_CACHE["nodes_by_key"].get(
            _node_key(row["label"], row["source_file"], row["location"])
        )
        if graph_node:
            node_id = str(graph_node["id"])
            row["graph_id"] = node_id
            matched_ids.add(node_id)
            viz_nodes.append(
                {
                    "id": node_id,
                    "label": row["label"],
                    "community": row.get("community"),
                    "source_file": row["source_file"],
                    "vault_path": vault_path,
                }
            )

    viz_edges: list[dict[str, Any]] = []
    for link in _GRAPH_CACHE["links"]:
        if not isinstance(link, dict):
            continue
        src = str(link.get("source") or "")
        tgt = str(link.get("target") or "")
        if src in matched_ids and tgt in matched_ids:
            viz_edges.append(
                {
                    "from": src,
                    "to": tgt,
                    "relation": link.get("relation") or "related",
                }
            )

    documents = _group_documents(query_nodes)
    summary = parsed["summary"]
    headline = _format_headline(summary, documents)

    return {
        "answer": raw,
        "headline": headline,
        "summary": summary,
        "documents": documents,
        "graph": {
            "nodes": viz_nodes,
            "edges": viz_edges,
            "matched": len(matched_ids),
            "total_parsed": len(query_nodes),
        },
    }


def _format_headline(summary: dict[str, Any], documents: list[dict[str, Any]]) -> str:
    section_count = sum(len(d.get("sections") or []) for d in documents)
    count = section_count or summary.get("node_count") or 0
    algo = summary.get("algorithm") or "BFS"
    depth = summary.get("depth")
    doc_count = len(documents)
    depth_bit = f" · depth {depth}" if depth is not None else ""
    graph_total = summary.get("node_count")
    extra = ""
    if graph_total and section_count and graph_total > section_count:
        extra = f" ({graph_total} in graph, {section_count} shown)"
    if doc_count == 1:
        doc = documents[0]
        name = doc["source_file"].rsplit("/", 1)[-1]
        return f"Found {count} related sections in {name}{extra} ({algo}{depth_bit})"
    if doc_count:
        return f"Found {count} sections across {doc_count} documents{extra} ({algo}{depth_bit})"
    return f"Graph traversal complete ({algo}{depth_bit})"


def graphify_query_enriched(
    question: str,
    *,
    budget: int | None = None,
    history: list[dict[str, str]] | None = None,
    last_entity: str | None = None,
) -> dict[str, Any]:
    return route_query(question, budget=budget, history=history, last_entity=last_entity)


def format_graphify_chat_reply(result: dict[str, Any], *, max_docs: int = 8, max_sections: int = 14) -> str:
    """Human-readable chat answer — same data as Graph tab, no raw NODE dump."""
    headline = str(result.get("headline") or "").strip()
    documents = result.get("documents") or []
    if not documents:
        return headline or str(result.get("answer") or "(no results)")

    lines = [f"**{headline}**", ""]
    for doc in documents[:max_docs]:
        file_name = doc["source_file"].rsplit("/", 1)[-1]
        vault = doc.get("vault_path") or source_file_to_vault(doc["source_file"])
        sections = doc.get("sections") or []
        lines.append(f"### {file_name}")
        lines.append(f"`{vault}`")
        for sec in sections[:max_sections]:
            lines.append(f"- **{sec['label']}** — {sec.get('location', '')}")
        if len(sections) > max_sections:
            lines.append(f"- _…and {len(sections) - max_sections} more sections_")
        lines.append("")

    if len(documents) > max_docs:
        lines.append(f"_…and {len(documents) - max_docs} more documents_")
        lines.append("")

    graph = result.get("graph") or {}
    edge_count = len(graph.get("edges") or [])
    if edge_count:
        lines.append(
            f"_{edge_count} relationships in subgraph — open the **Graph** tab for the visual map._"
        )
    else:
        lines.append("_Open the **Graph** tab for the visual subgraph._")

    return "\n".join(lines).strip()
