"""Tier-1 backend repo scan — deterministic extraction, vault markdown output."""

from __future__ import annotations

import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import vault_root_path
from src.integrations.codebase_vault_refs import (
    CODEBASE_INDEX_REL,
    codebase_reference_markdown,
    codebase_scan_metadata,
    build_codebase_index_markdown,
)
from src.integrations.markdown_sections import extract_markdown_section, readme_feature_excerpt, replace_or_append_section
from src.integrations.backend_deprecation import (
    build_cross_repo_relations,
    build_deprecation_map_markdown,
    deprecation_section_markdown,
    extract_deprecation_signals,
)
from src.integrations.backend_repos import (
    BackendRepo,
    default_branch,
    ensure_repo_branch,
    list_backend_repos,
    manifest_repo,
    read_manifest,
)
from src.integrations.business_vault import BUSINESS_PREFIX, write_business_note
from src.integrations.cache_store import read_cache, utc_now, write_cache

SCAN_CACHE = "backend_scan_state.json"

_SKIP_DIRS = {
    ".git",
    "bin",
    "obj",
    "node_modules",
    ".vs",
    "packages",
    "dist",
    "build",
    "TestResults",
}

_EXT_LANG = {
    ".cs": "C#",
    ".proto": "Protobuf",
    ".sql": "SQL",
    ".json": "JSON",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".md": "Markdown",
    ".tsx": "TypeScript",
    ".ts": "TypeScript",
    ".js": "JavaScript",
    ".py": "Python",
    ".go": "Go",
}

_ROUTE_RE = re.compile(
    r"\[(?:HttpGet|HttpPost|HttpPut|HttpDelete|Route)\(?\"([^\"]{2,120})\"",
    re.I,
)
_GRPC_RE = re.compile(r"^\s*rpc\s+(\w+)", re.M)
_DBCTX_RE = re.compile(r"class\s+(\w+DbContext)\b")
_INFRA_RE = re.compile(
    r"\b(RabbitMQ|Redis|Consul|Elasticsearch|Sentry|EntityFramework|SqlServer|PostgreSQL|Kafka)\b",
    re.I,
)


def _walk_files(repo_path: Path, *, limit: int = 8000) -> list[Path]:
    found: list[Path] = []
    if not repo_path.is_dir():
        return found
    for path in repo_path.rglob("*"):
        if len(found) >= limit:
            break
        if not path.is_file():
            continue
        parts = set(path.parts)
        if parts & _SKIP_DIRS:
            continue
        if path.suffix.lower() in {".dll", ".exe", ".png", ".jpg", ".woff", ".ttf", ".zip"}:
            continue
        found.append(path)
    return found


def scan_repo(repo: BackendRepo, repo_path: Path) -> dict[str, Any]:
    files = _walk_files(repo_path)
    ext_counts: Counter[str] = Counter()
    sln_files: list[str] = []
    csproj_files: list[str] = []
    program_files: list[str] = []
    proto_files: list[str] = []
    docker_files: list[str] = []
    readme_excerpt = ""

    for f in files:
        rel = str(f.relative_to(repo_path))
        ext = f.suffix.lower()
        ext_counts[ext] += 1
        name = f.name.lower()
        if name.endswith(".sln"):
            sln_files.append(rel)
        elif name.endswith(".csproj"):
            csproj_files.append(rel)
        elif name == "program.cs":
            program_files.append(rel)
        elif name.endswith(".proto"):
            proto_files.append(rel)
        elif name in {"dockerfile", "docker-compose.yml", "docker-compose.yaml"} or name.startswith("dockerfile"):
            docker_files.append(rel)
        if name == "readme.md" and not readme_excerpt:
            try:
                readme_excerpt = readme_feature_excerpt(
                    f.read_text(encoding="utf-8", errors="replace")
                )
            except OSError:
                pass

    languages: Counter[str] = Counter()
    for ext, count in ext_counts.items():
        lang = _EXT_LANG.get(ext)
        if lang:
            languages[lang] += count

    routes: list[str] = []
    grpc_methods: list[str] = []
    db_contexts: list[str] = []
    infra_hits: Counter[str] = Counter()

    scan_text_files = [
        f
        for f in files
        if f.suffix.lower() in {".cs", ".proto", ".md", ".json", ".yaml", ".yml"}
        and f.stat().st_size < 400_000
    ][:400]

    for f in scan_text_files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for match in _ROUTE_RE.finditer(text):
            routes.append(match.group(1))
        for match in _GRPC_RE.finditer(text):
            grpc_methods.append(match.group(1))
        for match in _DBCTX_RE.finditer(text):
            db_contexts.append(match.group(1))
        for match in _INFRA_RE.finditer(text):
            infra_hits[match.group(1).lower()] += 1

    cross_refs: list[str] = []
    all_repo_ids = {r.id for r in list_backend_repos()}
    try:
        combined = " ".join(
            f.read_text(encoding="utf-8", errors="replace")[:50_000]
            for f in scan_text_files[:80]
        ).lower()
        for rid in all_repo_ids:
            group, name = rid.split("/", 1)
            if name.lower() in combined or group.lower() in combined:
                if rid != repo.id:
                    cross_refs.append(rid)
    except OSError:
        pass

    deprecation_signals = extract_deprecation_signals(repo, repo_path, files)
    deprecation = [s.to_dict() for s in deprecation_signals]

    return {
        "repo_id": repo.id,
        "local_path": str(repo_path),
        "file_count": len(files),
        "languages": dict(languages.most_common(8)),
        "solutions": sln_files[:20],
        "projects": csproj_files[:40],
        "program_entries": program_files[:20],
        "proto_files": proto_files[:20],
        "docker_files": docker_files[:15],
        "http_routes": sorted(set(routes))[:40],
        "grpc_methods": sorted(set(grpc_methods))[:40],
        "db_contexts": sorted(set(db_contexts))[:20],
        "infra": dict(infra_hits.most_common(12)),
        "cross_repo_refs": sorted(set(cross_refs))[:15],
        "deprecation_signals": deprecation,
        "deprecation_count": len(deprecation),
        "readme_excerpt": readme_excerpt.strip(),
        "scanned_at": utc_now(),
    }


def _scan_to_markdown(
    repo: BackendRepo,
    data: dict[str, Any],
    manifest_row: dict[str, Any] | None,
    *,
    deprecation_signals=None,
) -> str:
    branch = (manifest_row or {}).get("branch") or default_branch()
    sha = (manifest_row or {}).get("commit_sha") or "unknown"
    scan_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [
        f"# Backend scan: {repo.id}",
        "",
        "## Repository",
        "",
        f"- URL: `{repo.https_url}`",
        f"- Local path: `{data.get('local_path')}`",
        f"- Scan date: {scan_date}",
        f"- Branch: `{branch}`",
        f"- Commit: `{sha[:12] if sha != 'unknown' else sha}`",
        f"- Files scanned (cap): {data.get('file_count', 0)}",
        "",
    ]
    sha_display = sha[:12] if sha != "unknown" else sha
    lines.append(
        codebase_reference_markdown(
            repo,
            data,
            branch=branch,
            commit=sha_display,
        )
    )
    lines.extend(["", "## Technology", ""])
    langs = data.get("languages") or {}
    if langs:
        for lang, count in langs.items():
            lines.append(f"- {lang}: {count} files")
    else:
        lines.append("- (no classified source files)")

    lines.extend(["", "## Solution / projects", ""])
    for sln in data.get("solutions") or []:
        lines.append(f"- `{sln}`")
    if data.get("projects"):
        lines.append("")
        lines.append("### Projects")
        for proj in data.get("projects") or []:
            lines.append(f"- `{proj}`")

    if data.get("program_entries"):
        lines.extend(["", "## Entrypoints", ""])
        for entry in data.get("program_entries") or []:
            lines.append(f"- `{entry}`")

    if data.get("proto_files"):
        lines.extend(["", "## gRPC / Protobuf", ""])
        for proto in data.get("proto_files") or []:
            lines.append(f"- `{proto}`")
        if data.get("grpc_methods"):
            lines.append("")
            lines.append("Methods:")
            for method in data.get("grpc_methods") or []:
                lines.append(f"- `{method}`")

    if data.get("http_routes"):
        lines.extend(["", "## HTTP routes (sample)", ""])
        for route in data.get("http_routes") or []:
            lines.append(f"- `{route}`")

    if data.get("db_contexts"):
        lines.extend(["", "## Database contexts", ""])
        for ctx in data.get("db_contexts") or []:
            lines.append(f"- `{ctx}`")

    if data.get("infra"):
        lines.extend(["", "## Infrastructure signals", ""])
        for key, count in (data.get("infra") or {}).items():
            lines.append(f"- {key}: {count} mention(s)")

    if data.get("docker_files"):
        lines.extend(["", "## Docker", ""])
        for df in data.get("docker_files") or []:
            lines.append(f"- `{df}`")

    if data.get("cross_repo_refs"):
        lines.extend(["", "## Cross-repo references", ""])
        for ref in data.get("cross_repo_refs") or []:
            lines.append(f"- `{ref}`")

    if deprecation_signals is not None:
        lines.append(deprecation_section_markdown(deprecation_signals))

    readme = data.get("readme_excerpt") or ""
    if readme:
        lines.extend(["", "## README excerpt", "", readme, ""])

    lines.extend(
        [
            "",
            "## Business capabilities",
            "",
            "_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._",
            "",
        ]
    )
    return "\n".join(lines)


def scan_all_repos(
    *,
    force: bool = False,
    synthesize: bool = False,
    refresh_graphify: bool = False,
    branch: str | None = None,
    ensure_branch: bool = True,
) -> dict[str, Any]:
    target_branch = branch or default_branch()
    manifest = read_manifest()
    state = read_cache(SCAN_CACHE) or {"repos": {}}
    state_repos: dict[str, Any] = state.setdefault("repos", {})
    results: list[dict[str, Any]] = []
    scanned = 0
    skipped = 0
    all_signals = []
    repo_summaries: list[dict[str, Any]] = []
    skipped_repos: list[dict[str, Any]] = []

    for repo in list_backend_repos():
        row = manifest_repo(repo)
        repo_path = repo.local_path()
        if not repo_path.is_dir():
            results.append({"id": repo.id, "status": "missing", "error": "not cloned"})
            continue

        if ensure_branch:
            repo_branch = repo.scan_branch()
            branch_status = ensure_repo_branch(repo, branch=repo_branch)
            row = {**(row or {}), **branch_status}
            if branch_status.get("status") != "ready":
                skipped_repos.append(
                    {
                        "id": repo.id,
                        "status": branch_status.get("status", "branch_error"),
                        "error": branch_status.get("error", ""),
                        "branch": branch_status.get("branch"),
                    }
                )
                results.append(
                    {
                        "id": repo.id,
                        "status": branch_status.get("status", "branch_error"),
                        "error": branch_status.get("error", ""),
                        "branch": branch_status.get("branch"),
                    }
                )
                continue

        sha = (row or {}).get("commit_sha") or ""
        repo_branch = repo.scan_branch()
        prev = state_repos.get(repo.id) or {}
        cache_key = f"{repo_branch}:{sha}"
        if not force and sha and prev.get("cache_key") == cache_key and prev.get("vault_path"):
            skipped += 1
            results.append({"id": repo.id, "status": "unchanged", "vault_path": prev.get("vault_path")})
            continue

        data = scan_repo(repo, repo_path)
        from src.integrations.backend_deprecation import DeprecationSignal

        signals = [
            DeprecationSignal(
                repo_id=d["repo_id"],
                kind=d["kind"],
                symbol=d["symbol"],
                file_path=d["file_path"],
                line=d.get("line") or 0,
                excerpt=d.get("excerpt") or "",
                replacement_hint=d.get("replacement_hint") or "",
                related_repos=list(d.get("related_repos") or []),
            )
            for d in data.get("deprecation_signals") or []
        ]
        all_signals.extend(signals)
        md = _scan_to_markdown(repo, data, row, deprecation_signals=signals)
        rel = f"Codebase/{repo.vault_slug()}.md"
        vault_dest = vault_root_path() / BUSINESS_PREFIX / rel
        if vault_dest.is_file():
            prior = vault_dest.read_text(encoding="utf-8")
            analyzed = extract_markdown_section(prior, "Code-analyzed features")
            if analyzed.strip():
                md = replace_or_append_section(
                    md,
                    "Code-analyzed features",
                    analyzed.strip(),
                    insert_before="Business capabilities",
                )
        write_result = write_business_note(
            rel,
            md,
            title=f"Backend scan: {repo.id}",
            topic="codebase",
            tags=["codebase", repo.group.replace("-", ""), "develop"],
            metadata=codebase_scan_metadata(repo, data),
            refresh_graphify=False,
        )

        if synthesize:
            from src.integrations.business_map_builder import append_scan_capabilities

            append_scan_capabilities(repo, data, write_result["vault_path"])

        kinds = sorted({s.kind for s in signals})
        repo_summaries.append(
            {
                "repo_id": repo.id,
                "branch": repo_branch,
                "vault_path": write_result["vault_path"],
                "deprecation_count": len(signals),
                "deprecation_kinds": kinds[:5],
                "scanned_at": data.get("scanned_at"),
            }
        )

        state_repos[repo.id] = {
            "commit_sha": sha,
            "branch": repo_branch,
            "cache_key": cache_key,
            "vault_path": write_result["vault_path"],
            "scanned_at": data.get("scanned_at"),
            "deprecation_count": len(signals),
        }
        scanned += 1
        results.append(
            {
                "id": repo.id,
                "status": "scanned",
                "vault_path": write_result["vault_path"],
                "branch": repo_branch,
                "deprecation_count": len(signals),
            }
        )

    relations = build_cross_repo_relations(all_signals)
    if repo_summaries:
        dep_map = build_deprecation_map_markdown(
            branch="develop (default) · main (edge-monitoring, edge-manager, precache-manager)",
            repo_summaries=repo_summaries,
            all_signals=all_signals,
            relations=relations,
            skipped_repos=skipped_repos,
        )
        write_business_note(
            "Deprecated-Services-Map.md",
            dep_map,
            title="Deprecated services & legacy logic",
            topic="codebase",
            tags=["codebase", "deprecated", "develop"],
            refresh_graphify=False,
        )

    state["updated_at"] = utc_now()
    state["scan_branch"] = target_branch
    write_cache(SCAN_CACHE, state)

    write_business_note(
        CODEBASE_INDEX_REL,
        build_codebase_index_markdown(repo_summaries),
        title="Codebase index",
        topic="codebase",
        tags=["codebase", "index"],
        refresh_graphify=False,
    )

    summary = {
        "scanned": scanned,
        "skipped": skipped,
        "total": len(list_backend_repos()),
        "branch": target_branch,
        "deprecation_signals": len(all_signals),
        "cross_repo_relations": len(relations),
        "skipped_no_develop": len(skipped_repos),
        "results": results,
    }
    if refresh_graphify and scanned:
        from src.integrations.graphify_jobs import enqueue_graphify_after_write

        hook = enqueue_graphify_after_write(vault_path=BUSINESS_PREFIX, source="backend_scan")
        summary["graphify"] = hook
    return summary
