"""Tier-1 frontend repo scan — Next.js / React / Vite extraction."""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.integrations.business_vault import BUSINESS_PREFIX, write_business_note
from src.integrations.cache_store import read_cache, utc_now, write_cache
from src.integrations.frontend_repos import (
    FrontendRepo,
    default_branch,
    ensure_repo_branch,
    list_frontend_repos,
    manifest_repo,
)
from src.integrations.markdown_sections import readme_feature_excerpt

FRONTEND_SUBDIR = "Frontend"
SCAN_CACHE = "frontend_scan_state.json"
FRONTEND_INDEX_REL = "Frontend-Codebase-Index.md"
KB_DISCOVERY_PREFIX = "References/Filmnet-KB/knowledge/source-code-discovery"

_SKIP_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    ".next",
    "coverage",
    ".turbo",
    "out",
}

_EXT_LANG = {
    ".tsx": "TypeScript",
    ".ts": "TypeScript",
    ".jsx": "JavaScript",
    ".js": "JavaScript",
    ".vue": "Vue",
    ".css": "CSS",
    ".scss": "SCSS",
    ".md": "Markdown",
    ".json": "JSON",
}

_NEXT_PAGE_RE = re.compile(r"(?:pages/|app/)([^'\"\s]+?)(?:/page\.(tsx|jsx|ts|js)|\.(tsx|jsx))")
_API_ROUTE_RE = re.compile(r"(?:pages/api/|app/api/)([^'\"\s]+)")
_ENV_RE = re.compile(r"(?:NEXT_PUBLIC_|VITE_|REACT_APP_)([A-Z0-9_]+)")
_PKG_SCRIPT_RE = re.compile(r'"scripts"\s*:\s*\{([^}]+)\}', re.S)


def frontend_vault_path(repo: FrontendRepo) -> str:
    return f"{BUSINESS_PREFIX}/{FRONTEND_SUBDIR}/{repo.vault_slug()}.md"


def kb_discovery_path(repo: FrontendRepo) -> str:
    return f"{KB_DISCOVERY_PREFIX}/{repo.vault_slug()}.md"


def _walk_files(repo_path: Path, *, limit: int = 6000) -> list[Path]:
    found: list[Path] = []
    if not repo_path.is_dir():
        return found
    for path in repo_path.rglob("*"):
        if len(found) >= limit:
            break
        if not path.is_file():
            continue
        if set(path.parts) & _SKIP_DIRS:
            continue
        if path.suffix.lower() in {".png", ".jpg", ".woff", ".ttf", ".ico", ".webp", ".mp4"}:
            continue
        found.append(path)
    return found


def _read_package_json(repo_path: Path) -> dict[str, Any]:
    pkg = repo_path / "package.json"
    if not pkg.is_file():
        return {}
    try:
        return json.loads(pkg.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _detect_framework(pkg: dict[str, Any]) -> list[str]:
    deps = {**(pkg.get("dependencies") or {}), **(pkg.get("devDependencies") or {})}
    frameworks: list[str] = []
    if "next" in deps:
        frameworks.append(f"Next.js {deps.get('next', '')}".strip())
    if "react" in deps:
        frameworks.append(f"React {deps.get('react', '')}".strip())
    if "vite" in deps:
        frameworks.append(f"Vite {deps.get('vite', '')}".strip())
    if "@angular/core" in deps:
        frameworks.append("Angular")
    if "vue" in deps:
        frameworks.append(f"Vue {deps.get('vue', '')}".strip())
    return frameworks or ["(unknown — check package.json)"]


def scan_repo(repo: FrontendRepo, repo_path: Path) -> dict[str, Any]:
    files = _walk_files(repo_path)
    ext_counts: Counter[str] = Counter()
    pkg = _read_package_json(repo_path)
    readme_excerpt = ""
    docker_files: list[str] = []
    config_files: list[str] = []

    for f in files:
        ext = f.suffix.lower()
        ext_counts[ext] += 1
        rel = str(f.relative_to(repo_path))
        name = f.name.lower()
        if name in {"dockerfile", "docker-compose.yml", "docker-compose.yaml"} or name.startswith("dockerfile"):
            docker_files.append(rel)
        if name in {"next.config.js", "next.config.mjs", "next.config.ts", "vite.config.ts", "vite.config.js"}:
            config_files.append(rel)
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

    routes: set[str] = set()
    api_routes: set[str] = set()
    env_vars: set[str] = set()

    scan_files = [
        f
        for f in files
        if f.suffix.lower() in {".tsx", ".ts", ".jsx", ".js", ".env", ".example", ".md"}
        and f.stat().st_size < 200_000
    ][:300]

    for f in scan_files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = str(f.relative_to(repo_path)).replace("\\", "/")
        for match in _NEXT_PAGE_RE.finditer(rel + " " + text[:2000]):
            route = match.group(1).strip("/")
            if route and not route.startswith("_"):
                routes.add("/" + route.replace("/page", ""))
        for match in _API_ROUTE_RE.finditer(rel):
            api_routes.add("/api/" + match.group(1).strip("/"))
        for match in _ENV_RE.finditer(text):
            env_vars.add(match.group(0))

    scripts = list((pkg.get("scripts") or {}).keys())[:20]
    deps = sorted({**(pkg.get("dependencies") or {}), **(pkg.get("devDependencies") or {})}.keys())[:40]

    return {
        "repo_id": repo.id,
        "local_path": str(repo_path),
        "file_count": len(files),
        "languages": dict(languages.most_common(8)),
        "frameworks": _detect_framework(pkg),
        "package_name": str(pkg.get("name") or repo.name),
        "scripts": scripts,
        "dependencies_sample": deps,
        "routes": sorted(routes)[:50],
        "api_routes": sorted(api_routes)[:30],
        "env_vars": sorted(env_vars)[:40],
        "docker_files": docker_files[:10],
        "config_files": config_files[:10],
        "readme_excerpt": readme_excerpt.strip(),
        "scanned_at": utc_now(),
    }


def _codebase_reference(repo: FrontendRepo, data: dict[str, Any], *, branch: str, commit: str) -> str:
    scan_vp = frontend_vault_path(repo)
    kb_vp = kb_discovery_path(repo)
    local_path = str(data.get("local_path") or repo.local_path())
    from src.config import vault_root_path

    kb_exists = (vault_root_path() / kb_vp).is_file()
    lines = [
        "## Codebase reference",
        "",
        "Clio **auto-learn** anchor — links this vault note to the local git clone.",
        "",
        "| Field | Value |",
        "| --- | --- |",
        f"| Repo ID | `{repo.id}` |",
        f"| Stack | frontend |",
        f"| Local clone | `{local_path}` |",
        f"| Git URL | `{repo.https_url}` |",
        f"| Branch | `{branch}` |",
        f"| Commit | `{commit}` |",
        f"| Vault scan | `{scan_vp}` |",
        f"| KB discovery | `{'✓ ' + kb_vp if kb_exists else '_(run ./run.sh sync-knowledge)_'}` |",
        f"| Tier-1 rescan | `./run.sh frontend-scan --force` |",
        "",
        "### Related vault",
        "",
        "- [[Codebase-Index]]",
        "- [[Frontend-Codebase-Index]]",
        "- [[Filmnet-System-Map]]",
    ]
    if kb_exists:
        lines.append(f"- `{kb_vp}`")
    return "\n".join(lines)


def _scan_to_markdown(
    repo: FrontendRepo,
    data: dict[str, Any],
    manifest_row: dict[str, Any] | None,
) -> str:
    branch = (manifest_row or {}).get("branch") or default_branch()
    sha = (manifest_row or {}).get("commit_sha") or "unknown"
    scan_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sha_display = sha[:12] if sha != "unknown" else sha
    lines = [
        f"# Frontend scan: {repo.id}",
        "",
        "## Repository",
        "",
        f"- URL: `{repo.https_url}`",
        f"- Local path: `{data.get('local_path')}`",
        f"- Scan date: {scan_date}",
        f"- Branch: `{branch}`",
        f"- Commit: `{sha_display}`",
        f"- Files scanned (cap): {data.get('file_count', 0)}",
        "",
        _codebase_reference(repo, data, branch=branch, commit=sha_display),
        "",
        "## Technology",
        "",
    ]
    for fw in data.get("frameworks") or []:
        lines.append(f"- {fw}")
    langs = data.get("languages") or {}
    if langs:
        lines.append("")
        lines.append("### Languages (file counts)")
        for lang, count in langs.items():
            lines.append(f"- {lang}: {count}")

    if data.get("scripts"):
        lines.extend(["", "## npm scripts", ""])
        for script in data.get("scripts") or []:
            lines.append(f"- `{script}`")

    if data.get("dependencies_sample"):
        lines.extend(["", "## Key dependencies (sample)", ""])
        for dep in data.get("dependencies_sample") or []:
            lines.append(f"- `{dep}`")

    if data.get("routes"):
        lines.extend(["", "## Routes / pages (sample)", ""])
        for route in data.get("routes") or []:
            lines.append(f"- `{route}`")

    if data.get("api_routes"):
        lines.extend(["", "## API routes (sample)", ""])
        for route in data.get("api_routes") or []:
            lines.append(f"- `{route}`")

    if data.get("env_vars"):
        lines.extend(["", "## Environment variables (names only)", ""])
        for var in data.get("env_vars") or []:
            lines.append(f"- `{var}`")

    if data.get("docker_files"):
        lines.extend(["", "## Docker", ""])
        for df in data.get("docker_files") or []:
            lines.append(f"- `{df}`")

    if data.get("config_files"):
        lines.extend(["", "## Config", ""])
        for cf in data.get("config_files") or []:
            lines.append(f"- `{cf}`")

    readme = data.get("readme_excerpt") or ""
    if readme:
        lines.extend(["", "## README excerpt", "", readme, ""])

    lines.extend(
        [
            "",
            "## Product surface",
            "",
            "_Tier-1 scan from `config/frontend_repos.yaml`. For deeper discovery see Filmnet-KB "
            "source-code-discovery note when mirrored._",
            "",
        ]
    )
    return "\n".join(lines)


def build_frontend_index_markdown(summaries: list[dict[str, Any]] | None = None) -> str:
    from src.config import vault_root_path

    by_id = {str(s.get("repo_id") or ""): s for s in (summaries or [])}
    lines = [
        "# Frontend codebase index",
        "",
        "Registry of Filmnet frontend repos mirrored in the vault (Obsidian `References/Business/Frontend/`).",
        "",
        "See also [[Codebase-Index]] · [[Filmnet-System-Map]] · `config/frontend_repos.yaml`.",
        "",
        "| Repo | Branch | Local clone | Vault scan | KB discovery | Rescan |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for repo in list_frontend_repos():
        row = by_id.get(repo.id) or {}
        scan_vp = frontend_vault_path(repo)
        kb_vp = kb_discovery_path(repo)
        local = str(repo.local_path())
        cloned = "✓" if Path(local).is_dir() else "—"
        kb = "✓" if (vault_root_path() / kb_vp).is_file() else "—"
        scan = "✓" if (vault_root_path() / scan_vp).is_file() else "—"
        branch = str(row.get("branch") or repo.scan_branch())
        lines.append(
            f"| `{repo.id}` | `{branch}` | {cloned} `{local}` | {scan} `{scan_vp}` | {kb} | "
            f"`./run.sh frontend-scan --force` |"
        )
    lines.extend(
        [
            "",
            "## Commands",
            "",
            "- `./run.sh frontend-clone` — clone/pull repos under `Develop/frontend/` (or `local_path` overrides)",
            "- `./run.sh frontend-scan` — tier-1 scan → `References/Business/Frontend/`",
            "- `./run.sh codebase-sync` — backend + frontend clone, scan, graphify rebuild",
            "",
        ]
    )
    return "\n".join(lines)


def scan_all_repos(
    *,
    force: bool = False,
    refresh_graphify: bool = False,
    ensure_branch: bool = True,
) -> dict[str, Any]:
    state = read_cache(SCAN_CACHE) or {"repos": {}}
    state_repos: dict[str, Any] = state.setdefault("repos", {})
    results: list[dict[str, Any]] = []
    scanned = 0
    skipped = 0
    repo_summaries: list[dict[str, Any]] = []

    for repo in list_frontend_repos():
        row = manifest_repo(repo)
        repo_path = repo.local_path()
        if not repo_path.is_dir():
            results.append({"id": repo.id, "status": "missing", "error": "not cloned"})
            continue

        if ensure_branch:
            branch_status = ensure_repo_branch(repo)
            row = {**(row or {}), **branch_status}
            if branch_status.get("status") not in {"ready", "wrong_branch"}:
                # Allow scan on local clones when network/git branch checkout fails
                if (repo_path / ".git").is_dir() and branch_status.get("status") in {
                    "checkout_failed",
                    "branch_missing",
                }:
                    row = {**(row or {}), "branch": branch_status.get("branch") or repo.scan_branch()}
                else:
                    results.append(
                        {
                            "id": repo.id,
                            "status": branch_status.get("status", "branch_error"),
                            "error": branch_status.get("error", ""),
                        }
                    )
                    continue

        sha = (row or {}).get("commit_sha") or ""
        repo_branch = repo.scan_branch()
        prev = state_repos.get(repo.id) or {}
        cache_key = f"{repo_branch}:{sha}"
        rel = f"{FRONTEND_SUBDIR}/{repo.vault_slug()}.md"
        if not force and sha and prev.get("cache_key") == cache_key and prev.get("vault_path"):
            skipped += 1
            results.append({"id": repo.id, "status": "unchanged", "vault_path": prev.get("vault_path")})
            continue

        data = scan_repo(repo, repo_path)
        md = _scan_to_markdown(repo, data, row)
        write_result = write_business_note(
            rel,
            md,
            title=f"Frontend scan: {repo.id}",
            topic="frontend",
            tags=["frontend", "codebase", repo.group.replace("-", "")],
            metadata={
                "frontend_repo_id": repo.id,
                "frontend_vault_slug": repo.vault_slug(),
                "frontend_local_path": str(data.get("local_path") or repo.local_path()),
            },
            refresh_graphify=False,
        )

        repo_summaries.append(
            {
                "repo_id": repo.id,
                "branch": repo_branch,
                "vault_path": write_result["vault_path"],
                "scanned_at": data.get("scanned_at"),
            }
        )
        state_repos[repo.id] = {
            "commit_sha": sha,
            "branch": repo_branch,
            "cache_key": cache_key,
            "vault_path": write_result["vault_path"],
            "scanned_at": data.get("scanned_at"),
        }
        scanned += 1
        results.append({"id": repo.id, "status": "scanned", "vault_path": write_result["vault_path"]})

    state["updated_at"] = utc_now()
    write_cache(SCAN_CACHE, state)

    write_business_note(
        FRONTEND_INDEX_REL,
        build_frontend_index_markdown(repo_summaries),
        title="Frontend codebase index",
        topic="frontend",
        tags=["frontend", "codebase", "index"],
        refresh_graphify=False,
    )

    summary = {
        "scanned": scanned,
        "skipped": skipped,
        "total": len(list_frontend_repos()),
        "results": results,
    }
    if refresh_graphify and scanned:
        from src.integrations.graphify_jobs import enqueue_graphify_after_write

        hook = enqueue_graphify_after_write(vault_path=BUSINESS_PREFIX, source="frontend_scan")
        summary["graphify"] = hook
    return summary
