"""Deep backend repo analysis — local clone excerpts + 14B → vault auto-update."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

from src.config import get_settings, vault_root_path
from src.integrations.backend_repos import BackendRepo, list_backend_repos
from src.integrations.codebase_vault_refs import (
    repo_for_vault_path,
    repo_from_vault_body,
    vault_scan_path,
)
from src.integrations.cache_store import append_audit, utc_now
from src.integrations.codebase_repo_query import resolve_repo_from_question
from src.integrations.entity_query import _load_body
from src.integrations.business_vault import BUSINESS_PREFIX
from src.integrations.lmstudio import LMStudioError, run_lmstudio
from src.integrations.lmstudio_clio import ensure_clio_14b_model, model_14b_loaded
from src.integrations.markdown_sections import extract_markdown_section, replace_or_append_section
from src.integrations.prompt_loader import load_prompt

SECTION_HEADING = "Code-analyzed features"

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


class BackendAnalyzeError(RuntimeError):
    pass


def _score_file(rel: str) -> int:
    path = rel.lower()
    score = 0
    if "controller" in path:
        score += 10
    if "grpc" in path:
        score += 9
    if path.endswith(".proto"):
        score += 9
    if "subscriber" in path or "worker" in path:
        score += 7
    if "handler" in path or "service" in path:
        score += 5
    if "/test/" in path or path.startswith("test/") or ".test." in path:
        score -= 8
    if "mock" in path:
        score -= 2
    return score


def _walk_repo_files(repo_path: Path, *, limit: int = 6000) -> list[Path]:
    out: list[Path] = []
    if not repo_path.is_dir():
        return out
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in _SKIP_DIRS and not d.startswith(".")]
        root_path = Path(root)
        for name in files:
            if len(out) >= limit:
                return out
            suffix = Path(name).suffix.lower()
            if suffix not in {".cs", ".proto"}:
                continue
            out.append(root_path / name)
    return out


def collect_analysis_excerpts(repo: BackendRepo, *, max_chars: int = 14_000) -> str:
    repo_path = repo.local_path()
    if not repo_path.is_dir():
        return ""

    ranked: list[tuple[int, Path]] = []
    for path in _walk_repo_files(repo_path):
        rel = str(path.relative_to(repo_path))
        score = _score_file(rel)
        if score <= 0:
            continue
        try:
            if path.stat().st_size > 90_000:
                continue
        except OSError:
            continue
        ranked.append((score, path))

    ranked.sort(key=lambda row: (-row[0], str(row[1])))
    blocks: list[str] = []
    used = 0
    for _, path in ranked[:40]:
        rel = str(path.relative_to(repo_path))
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        lang = "protobuf" if path.suffix.lower() == ".proto" else "csharp"
        excerpt = "\n".join(text.splitlines()[:100])[:2400]
        block = f"### `{rel}`\n```{lang}\n{excerpt}\n```\n"
        if used + len(block) > max_chars:
            break
        blocks.append(block)
        used += len(block)
    return "\n".join(blocks)


def existing_analysis(repo: BackendRepo) -> str:
    return extract_markdown_section(_load_body(vault_scan_path(repo)) or "", SECTION_HEADING)


def _repos_from_cross_refs(body: str, seen: set[str]) -> list[BackendRepo]:
    section = extract_markdown_section(body, "Cross-repo references")
    if not section:
        section = extract_markdown_section(body, "Cross-repo codebases")
    found: list[BackendRepo] = []
    for match in re.finditer(r"`([^`]+/[^`]+)`", section):
        rid = match.group(1).strip()
        for repo in list_backend_repos():
            if repo.id == rid and repo.id not in seen:
                found.append(repo)
                seen.add(repo.id)
                break
    return found


def resolve_related_repos(
    question: str,
    result: dict[str, Any] | None = None,
    *,
    max_repos: int = 2,
) -> list[BackendRepo]:
    by_id: dict[str, BackendRepo] = {r.id: r for r in list_backend_repos()}
    ordered: list[BackendRepo] = []
    seen: set[str] = set()

    primary = resolve_repo_from_question(question)
    if primary is not None:
        ordered.append(primary)
        seen.add(primary.id)

    for doc in (result or {}).get("documents") or []:
        vp = str(doc.get("vault_path") or "")
        body = _load_body(vp) if vp else ""
        parsed = repo_from_vault_body(body, vp) or repo_for_vault_path(vp)
        if parsed is not None and parsed.id not in seen:
            ordered.append(parsed)
            seen.add(parsed.id)
            for extra in _repos_from_cross_refs(body, seen):
                ordered.append(extra)

        stem = Path(vp).stem
        for repo in list_backend_repos():
            if repo.vault_slug() == stem and repo.id not in seen:
                ordered.append(repo)
                seen.add(repo.id)

    for repo_id in by_id:
        group, _, name = repo_id.partition("/")
        if repo_id in seen:
            continue
        q = (question or "").lower()
        if group in q and name.replace(".", " ") in q.replace("/", " "):
            ordered.append(by_id[repo_id])
            seen.add(repo_id)

    return ordered[:max_repos]


def _analyze_with_lmstudio(repo: BackendRepo, excerpts: str) -> str:
    settings = get_settings()
    system = load_prompt("backend-repo-analyze-system.md")
    prompt = (
        f"Repository: {repo.id}\n"
        f"Branch: {repo.scan_branch()}\n"
        f"Local clone: {repo.local_path()}\n\n"
        f"Code excerpts:\n{excerpts}"
    )
    result = run_lmstudio(
        prompt,
        system=system,
        model=settings.clio_backend_analyze_model_id,
        max_tokens=1400,
        temperature=0.15,
        max_prompt_chars=16_000,
        timeout=180.0,
        usage_agent="business",
        usage_route="backend_repo_analyze",
    )
    return result.text.strip()


def upsert_analysis_in_vault(repo: BackendRepo, analysis_body: str) -> str:
    vault_rel = vault_scan_path(repo)
    dest = vault_root_path() / vault_rel
    if not dest.is_file():
        raise BackendAnalyzeError(f"Missing scan note — run ./run.sh backend-scan first: {vault_rel}")

    text = dest.read_text(encoding="utf-8")
    stamped = (
        f"_Auto-analyzed from local clone ({utc_now()}) · model 14B · `{repo.id}`_\n\n"
        f"{analysis_body.strip()}\n"
    )
    updated = replace_or_append_section(
        text,
        SECTION_HEADING,
        stamped,
        insert_before="Business capabilities",
    )
    dest.write_text(updated, encoding="utf-8")
    append_audit(
        "backend_repo_analyze",
        repo_id=repo.id,
        vault_path=vault_rel,
        chars=len(analysis_body),
    )
    return vault_rel


def analyze_repo(
    repo: BackendRepo,
    *,
    force: bool = False,
    refresh_graphify: bool = True,
) -> dict[str, Any]:
    """Analyze one repo clone; update vault scan note."""
    if not force:
        prior = existing_analysis(repo)
        if prior and len(prior) > 200 and "_Auto-analyzed" in prior:
            return {
                "ok": True,
                "repo_id": repo.id,
                "vault_path": vault_scan_path(repo),
                "skipped": True,
                "analysis": prior,
            }

    if not repo.local_path().is_dir():
        raise BackendAnalyzeError(
            f"`{repo.id}` not cloned at {repo.local_path()} — run ./run.sh backend-clone"
        )

    excerpts = collect_analysis_excerpts(repo)
    if not excerpts:
        raise BackendAnalyzeError(f"No analyzable source files in {repo.id}")

    if not model_14b_loaded():
        boot = ensure_clio_14b_model()
        if not boot.get("ok"):
            detail = boot.get("detail") or "unknown"
            raise BackendAnalyzeError(
                f"LM Studio 14B not ready ({detail}) — run `./run.sh 14b-load` or load {get_settings().clio_backend_analyze_model_id}"
            )

    try:
        analysis = _analyze_with_lmstudio(repo, excerpts)
    except LMStudioError as exc:
        raise BackendAnalyzeError(str(exc)) from exc

    if not analysis or len(analysis.strip()) < 80:
        raise BackendAnalyzeError(f"Analysis too short for {repo.id}")

    vault_path = upsert_analysis_in_vault(repo, analysis)
    graphify: dict[str, Any] | None = None
    if refresh_graphify:
        from src.integrations.graphify_jobs import enqueue_graphify_after_write

        graphify = enqueue_graphify_after_write(vault_path=BUSINESS_PREFIX, source="backend_repo_analyze")

    return {
        "ok": True,
        "repo_id": repo.id,
        "vault_path": vault_path,
        "skipped": False,
        "analysis": analysis,
        "graphify": graphify,
    }


def auto_analyze_for_question(
    question: str,
    result: dict[str, Any] | None = None,
    *,
    force: bool = False,
) -> dict[str, Any]:
    """Analyze related repos when vault context is thin; returns summary for chat retry."""
    settings = get_settings()
    if not settings.clio_backend_auto_analyze:
        return {"ok": False, "reason": "disabled"}

    repos = resolve_related_repos(question, result)
    if not repos:
        return {"ok": False, "reason": "no_repos"}

    outcomes: list[dict[str, Any]] = []
    errors: list[str] = []
    for repo in repos:
        try:
            outcomes.append(analyze_repo(repo, force=force, refresh_graphify=len(outcomes) == 0))
        except BackendAnalyzeError as exc:
            errors.append(f"{repo.id}: {exc}")

    if not outcomes and errors:
        return {"ok": False, "reason": "analyze_failed", "errors": errors}

    return {
        "ok": bool(outcomes),
        "repos": [o["repo_id"] for o in outcomes],
        "vault_paths": [o["vault_path"] for o in outcomes],
        "outcomes": outcomes,
        "errors": errors,
    }
