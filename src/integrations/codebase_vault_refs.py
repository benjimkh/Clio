"""Vault ↔ local codebase links for Clio auto-learn and 14B deep analysis."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.config import vault_root_path
from src.integrations.backend_repos import BackendRepo, list_backend_repos
from src.integrations.business_vault import BUSINESS_PREFIX
from src.integrations.markdown_sections import extract_markdown_section, remove_markdown_section

KB_DISCOVERY_PREFIX = "References/Filmnet-KB/knowledge/source-code-discovery"
CODEBASE_INDEX_REL = "Codebase-Index.md"
SECTION_HEADING = "Codebase reference"


def vault_scan_path(repo: BackendRepo) -> str:
    return f"{BUSINESS_PREFIX}/Codebase/{repo.vault_slug()}.md"


def kb_discovery_path(repo: BackendRepo) -> str:
    return f"{KB_DISCOVERY_PREFIX}/{repo.vault_slug()}.md"


def vault_note_exists(relative: str) -> bool:
    return (vault_root_path() / relative).is_file()


def repo_for_vault_slug(slug: str) -> BackendRepo | None:
    for repo in list_backend_repos():
        if repo.vault_slug() == slug:
            return repo
    return None


def repo_for_vault_path(vault_path: str) -> BackendRepo | None:
    text = (vault_path or "").replace("\\", "/")
    match = re.search(r"/Codebase/([^/]+)\.md$", text, re.I)
    if match:
        return repo_for_vault_slug(match.group(1))
    match = re.search(r"source-code-discovery/([^/]+)\.md$", text, re.I)
    if match:
        return repo_for_vault_slug(match.group(1))
    return None


def parse_frontmatter_field(body: str, key: str) -> str:
    if not body.startswith("---"):
        return ""
    end = body.find("\n---", 3)
    if end < 0:
        return ""
    block = body[3:end]
    match = re.search(rf"^{re.escape(key)}:\s*(.+)$", block, re.M)
    if not match:
        return ""
    return match.group(1).strip().strip('"').strip("'")


def repo_from_vault_body(body: str, vault_path: str = "") -> BackendRepo | None:
    repo_id = parse_frontmatter_field(body, "backend_repo_id")
    if repo_id:
        for repo in list_backend_repos():
            if repo.id == repo_id:
                return repo
    slug = parse_frontmatter_field(body, "backend_vault_slug")
    if slug:
        return repo_for_vault_slug(slug)
    if vault_path:
        return repo_for_vault_path(vault_path)
    match = re.search(r"^\|\s*Repo ID\s*\|\s*`([^`]+)`", body, re.M)
    if match:
        rid = match.group(1).strip()
        for repo in list_backend_repos():
            if repo.id == rid:
                return repo
    return None


def related_vault_paths(repo: BackendRepo) -> list[str]:
    paths = [vault_scan_path(repo)]
    kb = kb_discovery_path(repo)
    if vault_note_exists(kb):
        paths.append(kb)
    return paths


def codebase_reference_markdown(
    repo: BackendRepo,
    data: dict[str, Any],
    *,
    branch: str,
    commit: str,
) -> str:
    scan_vp = vault_scan_path(repo)
    kb_vp = kb_discovery_path(repo)
    local_path = str(data.get("local_path") or repo.local_path())
    cloned = Path(local_path).is_dir()
    cross = data.get("cross_repo_refs") or []

    lines = [
        "## Codebase reference",
        "",
        "Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.",
        "",
        "| Field | Value |",
        "| --- | --- |",
        f"| Repo ID | `{repo.id}` |",
        f"| Local clone | `{local_path}` |",
        f"| Clone status | {'ready' if cloned else 'missing — run `./run.sh backend-clone`'} |",
        f"| Git URL | `{repo.https_url}` |",
        f"| Branch | `{branch}` |",
        f"| Commit | `{commit[:12] if commit and commit != 'unknown' else commit}` |",
        f"| Vault scan | `{scan_vp}` |",
    ]
    if vault_note_exists(kb_vp):
        lines.append(f"| KB discovery | `{kb_vp}` |")
    else:
        lines.append("| KB discovery | _(not mirrored — run `./run.sh sync-knowledge`)_ |")
    lines.append(f"| Deep analyze | `./run.sh backend-analyze {repo.id}` |")
    lines.append(f"| Tier-1 rescan | `./run.sh backend-scan --force` |")
    lines.append("")

    lines.extend(["### Related vault", ""])
    lines.append(f"- [[Deprecated-Services-Map]]")
    lines.append(f"- [[Filmnet-System-Map]]")
    if vault_note_exists(kb_vp):
        lines.append(f"- `{kb_vp}`")
    if cross:
        lines.append("")
        lines.append("### Cross-repo codebases")
        for ref in cross[:12]:
            parts = str(ref).split("/", 1)
            if len(parts) == 2:
                group, name = parts
                slug = f"{group}-{name.replace('.', '-')}"
                vp = f"{BUSINESS_PREFIX}/Codebase/{slug}.md"
                if vault_note_exists(vp):
                    lines.append(f"- `{ref}` → `{vp}`")
                else:
                    lines.append(f"- `{ref}`")
            else:
                lines.append(f"- `{ref}`")

    lines.extend(
        [
            "",
            "### Auto-learn (Clio)",
            "",
            "When chat/graph answers are thin, Clio:",
            "1. Resolves **Repo ID** / **Local clone** from this section",
            "2. Reads controllers, gRPC, and `.proto` from the clone",
            "3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note",
            "",
        ]
    )
    return "\n".join(lines)


def build_codebase_index_markdown(
    summaries: list[dict[str, Any]] | None = None,
) -> str:
    """Master index: every backend repo → vault scan + clone path."""
    by_id = {str(s.get("repo_id") or ""): s for s in (summaries or [])}
    lines = [
        "# Codebase index",
        "",
        "Registry of Filmnet backend repos mirrored in the vault. Clio uses this for **auto-learn** and 14B deep analysis.",
        "",
        "See also [[Frontend-Codebase-Index]] · [[Filmnet-System-Map]] · [[Deprecated-Services-Map]] · `config/backend_repos.yaml`.",
        "",
        "| Repo | Branch | Local clone | Vault scan | KB discovery | Analyze |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for repo in list_backend_repos():
        row = by_id.get(repo.id) or {}
        scan_vp = vault_scan_path(repo)
        kb_vp = kb_discovery_path(repo)
        local = str(repo.local_path())
        cloned = "✓" if Path(local).is_dir() else "—"
        kb = "✓" if vault_note_exists(kb_vp) else "—"
        scan = "✓" if vault_note_exists(scan_vp) else "—"
        branch = str(row.get("branch") or repo.scan_branch())
        lines.append(
            f"| `{repo.id}` | `{branch}` | {cloned} `{local}` | {scan} `{scan_vp}` | {kb} | "
            f"`./run.sh backend-analyze {repo.id}` |"
        )
    lines.extend(
        [
            "",
            "## Commands",
            "",
            "- `./run.sh backend-clone` — clone/pull all repos under `Develop/backend/`",
            "- `./run.sh backend-scan` — tier-1 scan → `References/Business/Codebase/`",
            "- `./run.sh backend-analyze <group/name>` — 14B code dig → `Code-analyzed features`",
            "- `./run.sh frontend-clone` / `frontend-scan` — frontend repos → `References/Business/Frontend/`",
            "- `./run.sh codebase-sync` — full backend + frontend clone, scan, graphify",
            "",
        ]
    )
    return "\n".join(lines)


def codebase_scan_metadata(repo: BackendRepo, data: dict[str, Any]) -> dict[str, str]:
    return {
        "backend_repo_id": repo.id,
        "backend_vault_slug": repo.vault_slug(),
        "backend_local_path": str(data.get("local_path") or repo.local_path()),
    }


def _parse_cross_refs_from_body(body: str) -> list[str]:
    section = extract_markdown_section(body, "Cross-repo references")
    refs: list[str] = []
    for line in section.splitlines():
        match = re.search(r"`([^`]+/[^`]+)`", line)
        if match:
            refs.append(match.group(1))
    return refs


def enrich_vault_scan_note(repo: BackendRepo) -> dict[str, Any] | None:
    """Patch Codebase reference + frontmatter on an existing scan note (no full rescan)."""
    from src.integrations.backend_repos import manifest_repo
    from src.integrations.business_vault import build_business_note, business_vault_path
    from src.integrations.entity_query import _load_body
    from src.integrations.markdown_sections import remove_markdown_section, replace_or_append_section

    vault_rel = vault_scan_path(repo)
    dest = vault_root_path() / vault_rel
    if not dest.is_file():
        return None

    raw = dest.read_text(encoding="utf-8")
    body = _load_body(vault_rel) or raw
    row = manifest_repo(repo) or {}
    branch = str(row.get("branch") or repo.scan_branch())
    sha = str(row.get("commit_sha") or "unknown")
    data = {
        "local_path": str(repo.local_path()),
        "cross_repo_refs": _parse_cross_refs_from_body(body),
    }
    ref_md = codebase_reference_markdown(
        repo,
        data,
        branch=branch,
        commit=sha[:12] if sha != "unknown" else sha,
    )
    ref_body = extract_markdown_section(f"# scan\n{ref_md}", SECTION_HEADING)
    body = remove_markdown_section(body, SECTION_HEADING)
    updated_body = replace_or_append_section(
        body,
        SECTION_HEADING,
        ref_body,
        insert_before="Technology",
    )
    note = build_business_note(
        updated_body,
        title=f"Backend scan: {repo.id}",
        topic="codebase",
        tags=["codebase", repo.group.replace("-", ""), "develop"],
        metadata=codebase_scan_metadata(repo, data),
    )
    dest.write_text(note, encoding="utf-8")
    return {"repo_id": repo.id, "vault_path": vault_rel}


def enrich_all_vault_codebase_refs() -> dict[str, Any]:
    """Backfill codebase reference blocks + index for all registered repos."""
    from src.integrations.business_vault import write_business_note

    updated: list[str] = []
    missing: list[str] = []
    for repo in list_backend_repos():
        row = enrich_vault_scan_note(repo)
        if row:
            updated.append(repo.id)
        else:
            missing.append(repo.id)

    write_business_note(
        CODEBASE_INDEX_REL,
        build_codebase_index_markdown(),
        title="Codebase index",
        topic="codebase",
        tags=["codebase", "index"],
        refresh_graphify=False,
    )
    return {"updated": updated, "missing_scan": missing, "index": CODEBASE_INDEX_REL}
