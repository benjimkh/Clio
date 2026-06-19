"""Vault browser — team tree, search, doc read."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.config import load_vault_map, vault_root_path
from src.integrations.business_vault import BUSINESS_PREFIX
from src.integrations.cache_store import read_cache

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_FM_LINE = re.compile(r"^(\w[\w_-]*):\s*(.+)$")


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    meta: dict[str, str] = {}
    for line in match.group(1).splitlines():
        m = _FM_LINE.match(line.strip())
        if m:
            meta[m.group(1)] = m.group(2).strip()
    body = text[match.end() :].lstrip("\n")
    return meta, body


def _classify_vault_path(vault_path: str) -> tuple[str, str, str]:
    """Return (team, topic, name) for dashboard tree grouping."""
    parts = vault_path.replace("\\", "/").split("/")
    if len(parts) >= 4 and parts[0] == "Filmnet":
        return parts[1], parts[2], "/".join(parts[3:])
    if len(parts) >= 2 and parts[0] == "References" and parts[1] == "Business":
        if len(parts) == 3:
            return "Business", "root", parts[2]
        return "Business", parts[2], "/".join(parts[3:])
    if len(parts) >= 3:
        return parts[0], parts[1], "/".join(parts[2:])
    return "General", "root", parts[-1] if parts else ""


def _split_vault_path(vault_path: str) -> tuple[str, str, str]:
    return _classify_vault_path(vault_path)


def _manifest_entries() -> list[dict[str, Any]]:
    manifest = read_cache("doc_manifest.json")
    files = manifest.get("files") or {}
    entries: list[dict[str, Any]] = []
    for _key, meta in files.items():
        if not isinstance(meta, dict):
            continue
        vault_path = str(meta.get("vault_path") or "")
        if not vault_path:
            continue
        team, topic, name = _split_vault_path(vault_path)
        entries.append(
            {
                "vault_path": vault_path,
                "team": team,
                "topic": topic,
                "name": name,
                "title": Path(name).stem.replace("_", " "),
                "source_repo": meta.get("source_repo"),
                "source_path": meta.get("source_path"),
                "upstream_status": meta.get("upstream_status") or "active",
                "sha256": meta.get("sha256"),
            }
        )
    return entries


def _business_vault_entries() -> list[dict[str, Any]]:
    """Clio-native business intel — backend scans, competitors, maps (not in sync-docs manifest)."""
    root = vault_root_path() / BUSINESS_PREFIX
    if not root.is_dir():
        return []
    entries: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*.md")):
        rel = str(path.relative_to(vault_root_path()))
        team, topic, name = _classify_vault_path(rel)
        meta, _ = _parse_frontmatter(path.read_text(encoding="utf-8")) if path.is_file() else ({}, "")
        entries.append(
            {
                "vault_path": rel,
                "team": team,
                "topic": topic,
                "name": name,
                "title": Path(name).stem.replace("-", " "),
                "source_repo": "clio",
                "source_path": None,
                "upstream_status": "native",
                "backend_repo_id": meta.get("backend_repo_id"),
                "frontend_repo_id": meta.get("frontend_repo_id"),
            }
        )
    return entries


def _team_native_entries() -> list[dict[str, Any]]:
    """Clio-published team guides (e.g. Filmnet/Backend/, Filmnet/Frontend/) — not in sync-docs manifest."""
    root = vault_root_path()
    prefixes = ("Filmnet/Backend/", "Filmnet/Frontend/")
    entries: list[dict[str, Any]] = []
    for prefix in prefixes:
        base = root / prefix
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.md")):
            rel = str(path.relative_to(root))
            team, topic, name = _classify_vault_path(rel)
            meta, _ = _parse_frontmatter(path.read_text(encoding="utf-8"))
            entries.append(
                {
                    "vault_path": rel,
                    "team": meta.get("team") or team,
                    "topic": meta.get("topic") or topic,
                    "name": name,
                    "title": Path(name).stem.replace("-", " "),
                    "source_repo": meta.get("source_repo") or "clio",
                    "source_path": meta.get("source_path"),
                    "upstream_status": meta.get("upstream_status") or "native",
                    "backend_repo_id": meta.get("backend_repo_id"),
                    "frontend_repo_id": meta.get("frontend_repo_id"),
                }
            )
    return entries


def _filmnet_kb_entries() -> list[dict[str, Any]]:
    """Synced Filmnet product KB under References/Filmnet-KB/."""
    root = vault_root_path() / "References/Filmnet-KB"
    if not root.is_dir():
        return []
    entries: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*.md")):
        rel = str(path.relative_to(vault_root_path()))
        team, topic, name = _classify_vault_path(rel)
        meta, _ = _parse_frontmatter(path.read_text(encoding="utf-8")) if path.is_file() else ({}, "")
        entries.append(
            {
                "vault_path": rel,
                "team": meta.get("team") or team,
                "topic": meta.get("topic") or topic,
                "name": name,
                "title": Path(name).stem.replace("-", " "),
                "source_repo": meta.get("source_repo") or "filmnet-knowledge",
                "source_path": meta.get("source_path"),
                "upstream_status": meta.get("upstream_status") or "active",
            }
        )
    return entries


def _all_vault_entries() -> list[dict[str, Any]]:
    seen: set[str] = set()
    merged: list[dict[str, Any]] = []
    for entry in _manifest_entries():
        vault_path = str(entry.get("vault_path") or "")
        if not vault_path or vault_path in seen:
            continue
        seen.add(vault_path)
        merged.append(entry)
    for entry in _business_vault_entries():
        vault_path = str(entry.get("vault_path") or "")
        if not vault_path or vault_path in seen:
            continue
        seen.add(vault_path)
        merged.append(entry)
    for entry in _team_native_entries():
        vault_path = str(entry.get("vault_path") or "")
        if not vault_path or vault_path in seen:
            continue
        seen.add(vault_path)
        merged.append(entry)
    for entry in _filmnet_kb_entries():
        vault_path = str(entry.get("vault_path") or "")
        if not vault_path or vault_path in seen:
            continue
        seen.add(vault_path)
        merged.append(entry)
    return merged


_BUSINESS_TOPIC_ORDER = ("root", "Codebase", "Competitors", "Learnings", "Features", "Filmnet-Site")

# Indra (legacy Android/TV) → Mobile/Legacy; Filmnet-KMP docs → Mobile/New; web frontends → Frontend/repos.
_MOBILE_LEGACY_SLUGS = frozenset({"scrat-indra"})
_MOBILE_TOPIC_ORDER = ("Legacy", "New")
_BACKEND_TOPIC_ORDER = (
    "index",
    "root",
    "architecture",
    "subscriptions",
    "catalog-api",
    "streaming-cdn",
    "playback-analytics",
    "integrations",
    "operations",
    "Codebase",
)
_FRONTEND_TOPIC_ORDER = (
    "index",
    "root",
    "architecture",
    "consumer-web",
    "tv-web",
    "admin",
    "marketing",
    "mobile-web",
    "repos",
)

# Business codebase scans live under References/Business/{Codebase,Frontend}/ but
# operators expect them under team folders in the tree.
_TEAM_CODEBASE_MIRRORS: tuple[tuple[str, str, str, str], ...] = ()
# Index notes at Business root — surface under team folders too.
_TEAM_INDEX_MIRRORS: tuple[tuple[str, str, str, str], ...] = (
    ("Business", "root", "Backend", "index"),
    ("Business", "root", "Frontend", "index"),
)
_INDEX_NOTE_NAMES = frozenset({"Codebase-Index.md", "Frontend-Codebase-Index.md"})


def _vault_slug(vault_path: str) -> str:
    return Path(str(vault_path or "").replace("\\", "/")).stem


def _is_mobile_legacy_entry(entry: dict[str, Any]) -> bool:
    slug = _vault_slug(str(entry.get("vault_path") or entry.get("name") or ""))
    if slug in _MOBILE_LEGACY_SLUGS:
        return True
    repo_id = str(entry.get("frontend_repo_id") or "").strip().lower()
    return repo_id == "scrat/indra"


def _backend_repo_topic_map() -> dict[str, str]:
    try:
        import yaml
        from src.config import CONFIG_DIR

        path = CONFIG_DIR / "backend_vault_topics.yaml"
        if not path.is_file():
            return {}
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        out: dict[str, str] = {}
        for topic in data.get("topics") or []:
            if not isinstance(topic, dict):
                continue
            tid = str(topic.get("id") or "")
            if tid in ("", "root", "architecture"):
                continue
            for repo_id in topic.get("repos") or []:
                out[str(repo_id)] = tid
        return out
    except Exception:
        return {}


def _backend_topic_for_scan(entry: dict[str, Any]) -> str:
    repo_id = str(entry.get("backend_repo_id") or "").strip()
    if repo_id:
        return _backend_repo_topic_map().get(repo_id, "operations")
    slug = _vault_slug(str(entry.get("vault_path") or ""))
    for repo_id, topic in _backend_repo_topic_map().items():
        if repo_id.replace("/", "-") == slug:
            return topic
    return "operations"


def _frontend_repo_topic_map() -> dict[str, str]:
    try:
        import yaml
        from src.config import CONFIG_DIR

        path = CONFIG_DIR / "frontend_vault_topics.yaml"
        if not path.is_file():
            return {}
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        out: dict[str, str] = {}
        for topic in data.get("topics") or []:
            if not isinstance(topic, dict):
                continue
            tid = str(topic.get("id") or "")
            if tid in ("", "root", "architecture"):
                continue
            for repo_id in topic.get("repos") or []:
                out[str(repo_id)] = tid
        return out
    except Exception:
        return {}


def _frontend_topic_for_scan(entry: dict[str, Any]) -> str:
    repo_id = str(entry.get("frontend_repo_id") or "").strip()
    if repo_id:
        return _frontend_repo_topic_map().get(repo_id, "mobile-web")
    slug = _vault_slug(str(entry.get("vault_path") or ""))
    for repo_id, topic in _frontend_repo_topic_map().items():
        if repo_id.replace("/", "-") == slug:
            return topic
    return "mobile-web"


def _topic_sort_key(team: str, topic: str) -> tuple[int, str]:
    if team == "Mobile":
        try:
            return (_MOBILE_TOPIC_ORDER.index(topic), topic.lower())
        except ValueError:
            return (99, topic.lower())
    if team == "Backend":
        try:
            return (_BACKEND_TOPIC_ORDER.index(topic), topic.lower())
        except ValueError:
            return (99, topic.lower())
    if team == "Frontend":
        try:
            return (_FRONTEND_TOPIC_ORDER.index(topic), topic.lower())
        except ValueError:
            return (99, topic.lower())
    if team == "Business":
        try:
            return (_BUSINESS_TOPIC_ORDER.index(topic), topic.lower())
        except ValueError:
            return (99, topic.lower())
    return (0, topic.lower())


def _append_mirror(
    by_team: dict[str, dict[str, list[dict[str, Any]]]],
    entry: dict[str, Any],
    *,
    dst_team: str,
    dst_topic: str,
) -> None:
    mirrored = {**entry, "team": dst_team, "topic": dst_topic, "tree_mirror": True}
    bucket = by_team.setdefault(dst_team, {}).setdefault(dst_topic, [])
    if not any(e.get("vault_path") == mirrored.get("vault_path") for e in bucket):
        bucket.append(mirrored)


def _inject_team_codebase_mirrors(
    by_team: dict[str, dict[str, list[dict[str, Any]]]],
) -> None:
    """Duplicate Business codebase scans into Backend / Mobile / Frontend team buckets."""
    for src_team, src_topic, dst_team, dst_topic in _TEAM_CODEBASE_MIRRORS:
        for entry in by_team.get(src_team, {}).get(src_topic, []):
            _append_mirror(by_team, entry, dst_team=dst_team, dst_topic=dst_topic)

    for entry in by_team.get("Business", {}).get("Frontend", []):
        if _is_mobile_legacy_entry(entry):
            _append_mirror(by_team, entry, dst_team="Mobile", dst_topic="Legacy")
        else:
            topic = _frontend_topic_for_scan(entry)
            _append_mirror(by_team, entry, dst_team="Frontend", dst_topic=topic)

    for entry in by_team.get("Business", {}).get("Codebase", []):
        if _is_mobile_legacy_entry(entry):
            _append_mirror(by_team, entry, dst_team="Mobile", dst_topic="Legacy")
        else:
            topic = _backend_topic_for_scan(entry)
            _append_mirror(by_team, entry, dst_team="Backend", dst_topic=topic)

    for src_team, src_topic, dst_team, dst_topic in _TEAM_INDEX_MIRRORS:
        for entry in by_team.get(src_team, {}).get(src_topic, []):
            name = str(entry.get("name") or "")
            if name not in _INDEX_NOTE_NAMES:
                continue
            _append_mirror(by_team, entry, dst_team=dst_team, dst_topic=dst_topic)


def _rebucket_mobile_topics(by_team: dict[str, dict[str, list[dict[str, Any]]]]) -> None:
    """Filmnet-KMP sync notes → Mobile/New; keep Legacy for Indra only."""
    mobile = by_team.get("Mobile")
    if not mobile:
        return
    legacy: list[dict[str, Any]] = list(mobile.pop("Legacy", []))
    new_bucket: list[dict[str, Any]] = list(mobile.pop("New", []))
    for topic, entries in list(mobile.items()):
        for entry in entries:
            if _is_mobile_legacy_entry(entry):
                legacy.append(entry)
            else:
                rebucketed = {**entry, "topic": "New", "mobile_subtopic": topic}
                new_bucket.append(rebucketed)
        mobile.pop(topic, None)
    if legacy:
        mobile["Legacy"] = legacy
    if new_bucket:
        mobile["New"] = new_bucket


def vault_tree() -> dict[str, Any]:
    cfg = load_vault_map()
    team_order = ["Business"] + [str(t) for t in (cfg.get("teams") or []) if str(t) != "Business"]
    by_team: dict[str, dict[str, list[dict[str, Any]]]] = {}

    for entry in _all_vault_entries():
        team = entry["team"]
        topic = entry["topic"]
        by_team.setdefault(team, {}).setdefault(topic, []).append(entry)

    _inject_team_codebase_mirrors(by_team)
    _rebucket_mobile_topics(by_team)

    teams_out: list[dict[str, Any]] = []
    # Always emit every configured team (even empty) so the tree matches vault_map.yaml.
    ordered = list(team_order)
    ordered += sorted(set(by_team.keys()) - set(ordered))

    for team in ordered:
        topics_map = by_team.get(team, {})
        topics_out: list[dict[str, Any]] = []
        for topic in sorted(topics_map.keys(), key=lambda t: _topic_sort_key(team, t)):
            files = sorted(topics_map[topic], key=lambda f: str(f.get("name") or "").lower())
            topics_out.append({"name": topic, "count": len(files), "files": files})
        teams_out.append(
            {
                "name": team,
                "count": sum(t["count"] for t in topics_out),
                "topics": topics_out,
                "configured": team in team_order,
            }
        )

    total = sum(t["count"] for t in teams_out)
    business = next((t for t in teams_out if t["name"] == "Business"), None)
    return {
        "teams": teams_out,
        "total": total,
        "vault_root": str(vault_root_path()),
        "native_teams": ["Business"] if business else [],
        "business_count": business["count"] if business else 0,
    }


def _matches_mobile_topic(entry: dict[str, Any], topic_f: str) -> bool:
    """Tree topics Legacy / New — KMP sync + Indra scans."""
    if topic_f == "Legacy":
        return _is_mobile_legacy_entry(entry)
    if topic_f == "New":
        path = str(entry.get("vault_path") or "")
        if path.startswith("Filmnet/Mobile/") and not _is_mobile_legacy_entry(entry):
            return True
        return False
    return entry.get("topic") == topic_f


def _matches_team_filter(entry: dict[str, Any], team_f: str) -> bool:
    """Team filter — Backend/Frontend/Business include mirrored vault paths."""
    if not team_f:
        return True
    if entry.get("team") == team_f:
        return True
    path = str(entry.get("vault_path") or "")
    if team_f == "Backend":
        if path.startswith("Filmnet/Backend/"):
            return True
        if path.startswith("References/Business/Codebase/"):
            return True
        return path.endswith("Codebase-Index.md")
    if team_f == "Frontend":
        if path.startswith("Filmnet/Frontend/"):
            return True
        if path.startswith("References/Business/Frontend/") and not _is_mobile_legacy_entry(
            {"vault_path": path}
        ):
            return True
        return path.endswith("Frontend-Codebase-Index.md")
    if team_f == "Mobile":
        if path.startswith("Filmnet/Mobile/"):
            return True
        return _is_mobile_legacy_entry({"vault_path": path})
    if team_f == "Business":
        if path.startswith("References/Business/"):
            return True
        if path.startswith("References/Filmnet-KB/"):
            return True
        return entry.get("team") == "Business"
    return False


def vault_search(
    query: str,
    *,
    team: str | None = None,
    topic: str | None = None,
    include_body: bool = True,
    limit: int = 50,
    graphify: bool | None = None,
    graphify_budget: int | None = None,
) -> dict[str, Any]:
    q = (query or "").strip().lower()
    team_f = (team or "").strip()
    topic_f = (topic or "").strip()
    root = vault_root_path()
    results: list[dict[str, Any]] = []

    for entry in _all_vault_entries():
        if not _matches_team_filter(entry, team_f):
            continue
        if topic_f:
            if team_f == "Mobile":
                if not _matches_mobile_topic(entry, topic_f):
                    continue
            elif entry["topic"] != topic_f:
                continue

        hay = " ".join(
            [
                entry.get("vault_path") or "",
                entry.get("name") or "",
                entry.get("title") or "",
                entry.get("source_path") or "",
                entry.get("team") or "",
                entry.get("topic") or "",
            ]
        ).lower()

        snippet = ""
        score = 0
        if q:
            if q in hay:
                score = 10
            else:
                terms = [t for t in re.split(r"\s+", q) if t]
                hits = sum(1 for t in terms if t in hay)
                if hits == 0 and include_body:
                    abs_path = root / entry["vault_path"]
                    if abs_path.is_file():
                        try:
                            text = abs_path.read_text(encoding="utf-8")
                            _, body = _parse_frontmatter(text)
                            body_l = body.lower()
                            body_hits = sum(1 for t in terms if t in body_l)
                            if body_hits:
                                score = body_hits
                                idx = body_l.find(terms[0])
                                if idx >= 0:
                                    start = max(0, idx - 40)
                                    snippet = body[start : start + 160].replace("\n", " ")
                        except OSError:
                            pass
                elif hits:
                    score = hits * 5
                else:
                    continue
            if q in (entry.get("name") or "").lower():
                score += 5
        else:
            score = 1

        if score > 0 or not q:
            results.append({**entry, "score": score, "snippet": snippet})

    results.sort(key=lambda r: (-r.get("score", 0), str(r.get("name") or "")))
    payload = {"query": query, "count": len(results), "results": results[: max(1, min(limit, 200))]}
    if not q:
        return payload
    try:
        from src.integrations.vault_search_hybrid import augment_with_graphify

        return augment_with_graphify(
            payload,
            q,
            team=team_f or None,
            topic=topic_f or None,
            limit=limit,
            graphify=graphify,
            budget=graphify_budget,
        )
    except Exception:
        return payload


def vault_read_doc(vault_relative: str) -> dict[str, Any]:
    rel = vault_relative.replace("\\", "/").lstrip("/")
    if ".." in rel.split("/"):
        raise ValueError("Invalid path")

    root = vault_root_path().resolve()
    path = (root / rel).resolve()
    if not str(path).startswith(str(root)):
        raise ValueError("Path outside vault")
    if not path.is_file():
        raise FileNotFoundError(rel)

    text = path.read_text(encoding="utf-8")
    meta, body = _parse_frontmatter(text)
    team, topic, name = _split_vault_path(rel)

    manifest = read_cache("doc_manifest.json")
    source = None
    for _k, m in (manifest.get("files") or {}).items():
        if isinstance(m, dict) and m.get("vault_path") == rel:
            source = m
            break

    return {
        "vault_path": rel,
        "team": meta.get("team") or team,
        "topic": meta.get("topic") or topic,
        "name": name,
        "title": Path(name).stem.replace("_", " "),
        "meta": meta,
        "body": body,
        "source": source,
        "upstream_status": meta.get("upstream_status") or "active",
    }
