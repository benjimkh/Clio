"""Tier-1 doc mirror: repos → Obsidian vault (0 LLM)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.config import corpus_path, load_vault_map, vault_root_path
from src.integrations.cache_store import append_audit, read_cache, utc_now, write_cache
from src.integrations.vault_map import (
    iter_repo_doc_files,
    manifest_key,
    repo_rel_path,
    resolve_repo_path,
    resolve_vault_target,
)
from src.integrations.graphify_bridge import is_available
from src.integrations.kanban_ops import note_sync_kanban
from src.integrations.obsidian_bootstrap import bootstrap_obsidian_vault
from src.integrations.vault_writer import build_note, mark_stale, sha256_file, write_note


def _manifest() -> dict[str, Any]:
    return read_cache("doc_manifest.json") or {"files": {}}


def _save_manifest(data: dict[str, Any]) -> None:
    write_cache("doc_manifest.json", data)


def sync_all(*, run_graphify: bool = True) -> dict[str, Any]:
    cfg = load_vault_map()
    vault_root = vault_root_path()
    obsidian_boot = bootstrap_obsidian_vault(vault_root=vault_root)
    team_root = str(cfg.get("vault_team_root") or "Filmnet")
    policy = cfg.get("sync_policy") or {}
    on_delete = str(policy.get("on_upstream_delete") or "mark_stale")

    manifest = _manifest()
    files: dict[str, Any] = dict(manifest.get("files") or {})
    stats = {
        "created": 0,
        "updated": 0,
        "unchanged": 0,
        "stale": 0,
        "errors": [],
        "repos": [],
    }

    for repo in cfg.get("repos") or []:
        repo_id = str(repo.get("id") or "")
        repo_path = resolve_repo_path(repo)
        optional = bool(repo.get("optional"))
        if not repo_id or repo_path is None:
            if optional:
                stats["repos"].append({"id": repo_id or "?", "skipped": True, "reason": "path not configured"})
                continue
            stats["errors"].append(f"repo missing: {repo_id}")
            continue

        seen: set[str] = set()
        repo_stats = {"id": repo_id, "scanned": 0, "created": 0, "updated": 0, "unchanged": 0}

        for src in iter_repo_doc_files(repo, repo_path=repo_path):
            try:
                rel = repo_rel_path(repo_path, src)
                key = manifest_key(repo_id, rel)
                seen.add(key)
                repo_stats["scanned"] += 1

                target = resolve_vault_target(rel, repo, team_root)
                dest = vault_root / target.vault_relative
                digest = sha256_file(src)
                prev = files.get(key) or {}

                if prev.get("sha256") == digest and dest.is_file():
                    repo_stats["unchanged"] += 1
                    stats["unchanged"] += 1
                    continue

                body = src.read_text(encoding="utf-8")
                note = build_note(
                    body,
                    team=target.team,
                    topic=target.topic,
                    source_repo=repo_id,
                    source_path=rel,
                    source_sha=digest,
                    upstream_status="active",
                )
                write_note(dest, note)
                files[key] = {
                    "vault_path": target.vault_relative,
                    "sha256": digest,
                    "source_path": rel,
                    "source_repo": repo_id,
                    "upstream_status": "active",
                }

                if prev.get("sha256"):
                    repo_stats["updated"] += 1
                    stats["updated"] += 1
                else:
                    repo_stats["created"] += 1
                    stats["created"] += 1
            except OSError as exc:
                stats["errors"].append(f"{repo_id}:{src}: {exc}")

        if on_delete == "mark_stale":
            prefix = f"{repo_id}|"
            for key, meta in list(files.items()):
                if not key.startswith(prefix) or key in seen:
                    continue
                if meta.get("upstream_status") == "removed":
                    continue
                vpath = vault_root / str(meta.get("vault_path") or "")
                if mark_stale(vpath):
                    meta = dict(meta)
                    meta["upstream_status"] = "removed"
                    files[key] = meta
                    stats["stale"] += 1

        stats["repos"].append(repo_stats)

    manifest["files"] = files
    _save_manifest(manifest)

    from src.integrations.people_index import build_people_index, write_graph_people_seeds
    from src.integrations.people_wikilinks import inject_people_wikilinks, write_people_vault_notes
    from src.integrations.teams_index import build_teams_index, write_teams_vault_notes

    people_index = build_people_index(manifest=manifest)
    graph_seed = write_graph_people_seeds(index=people_index)
    people_notes = write_people_vault_notes(index=people_index)
    wikilink_inject = inject_people_wikilinks(index=people_index)
    teams_index = build_teams_index(manifest=manifest)
    teams_notes = write_teams_vault_notes(index=teams_index)

    changed = stats["created"] + stats["updated"]
    overview = {
        "last_sync": utc_now(),
        "vault_root": str(vault_root),
        "obsidian": obsidian_boot,
        "corpus_path": str(corpus_path()),
        "changed_count": changed,
        "created": stats["created"],
        "updated": stats["updated"],
        "unchanged": stats["unchanged"],
        "stale_marked": stats["stale"],
        "total_manifest": len(files),
        "errors": stats["errors"],
        "repos": stats["repos"],
        "people_index": {"count": people_index.get("count", 0), "scanned_docs": people_index.get("scanned_docs", 0)},
        "graph_people_seed": str(graph_seed) if graph_seed else None,
        "people_vault_notes": people_notes,
        "people_wikilinks": wikilink_inject,
        "teams_index": {"count": teams_index.get("count", 0), "scanned_docs": teams_index.get("scanned_docs", 0)},
        "teams_vault_notes": teams_notes,
    }
    write_cache("sync_overview.json", overview)
    append_audit(
        "sync_docs",
        created=stats["created"],
        updated=stats["updated"],
        stale=stats["stale"],
        changed=changed,
    )

    if run_graphify and (changed > 0 or not is_available()):
        from src.integrations.graphify_jobs import enqueue_graphify_rebuild

        graphify_out = enqueue_graphify_rebuild(source="doc_sync")
        overview["graphify"] = graphify_out
        if graphify_out.get("graphify_error"):
            overview["graphify_error"] = graphify_out["graphify_error"]
        write_cache("sync_overview.json", overview)

    try:
        overview["kanban"] = note_sync_kanban(overview)
    except Exception as exc:
        overview["kanban"] = {"error": str(exc)[:500]}
    write_cache("sync_overview.json", overview)

    try:
        from src.integrations.iris_dispatch_worker import process_iris_dispatches

        overview["iris_dispatch"] = process_iris_dispatches()
    except Exception as exc:
        overview["iris_dispatch"] = {"errors": [str(exc)[:500]]}
    write_cache("sync_overview.json", overview)

    try:
        from src.integrations.entity_overrides import expire_resolved_overrides

        overview["entity_overrides"] = expire_resolved_overrides()
    except Exception as exc:
        overview["entity_overrides"] = {"error": str(exc)[:500]}

    return overview
