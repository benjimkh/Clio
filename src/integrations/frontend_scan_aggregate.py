"""Aggregate tier-1 frontend scan vault notes — deterministic, no LLM."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from src.integrations.business_vault import read_business_notes
from src.integrations.frontend_repos import FrontendRepo, list_frontend_repos

_BRANCH = re.compile(r"^- Branch: `([^`]+)`", re.M)
_COMMIT = re.compile(r"^- Commit: `([^`]+)`", re.M)
_BULLET = re.compile(r"^- `([^`]+)`", re.M)
_REPO_HEADER = re.compile(r"^# Frontend scan: (.+)$", re.M)
_NPM_SCRIPT = re.compile(r"^- `([^`]+)`", re.M)

_DOMAIN_BY_REPO: dict[str, str] = {
    "scrat/camila": "Consumer web (filmnet.ir)",
    "scrat/carla": "TV web (tv.filmnet.ir)",
    "scrat/anil": "Mobile web shell",
    "neptune/anouk": "Mobile web / hybrid",
    "filmnet-v2/filmnet-admin-panel": "VOD admin UI",
    "filmnet-v2/custom-landing": "Marketing landing pages",
    "scrat/indra": "Legacy Android/TV (Indra)",
}


@dataclass
class FrontendScanSummary:
    repo_id: str
    vault_path: str
    branch: str = ""
    commit: str = ""
    languages: list[str] = field(default_factory=list)
    frameworks: list[str] = field(default_factory=list)
    npm_scripts: list[str] = field(default_factory=list)
    routes: list[str] = field(default_factory=list)
    domain: str = ""


def _section(body: str, heading: str) -> str:
    pattern = rf"^## {re.escape(heading)}\b.*?^(?=## |\Z)"
    m = re.search(pattern, body, re.M | re.S)
    return m.group(0) if m else ""


def _bullets(section: str) -> list[str]:
    return [m.group(1) for m in _BULLET.finditer(section or "")]


def _repo_id_from_vault(vault_path: str, body: str) -> str:
    m = _REPO_HEADER.search(body or "")
    if m:
        return m.group(1).strip()
    slug = vault_path.rsplit("/", 1)[-1].replace(".md", "")
    for repo in list_frontend_repos():
        if repo.vault_slug() == slug:
            return repo.id
    return slug.replace("-", "/")


def parse_frontend_scan_note(vault_path: str, body: str) -> FrontendScanSummary:
    repo_id = _repo_id_from_vault(vault_path, body)
    branch_m = _BRANCH.search(body)
    commit_m = _COMMIT.search(body)
    tech = _section(body, "Technology")
    langs: list[str] = []
    frameworks: list[str] = []
    for line in (tech or "").splitlines():
        s = line.strip()
        if s.startswith("- ") and not s.startswith("- `"):
            frameworks.append(s[2:].strip())
        elif s.startswith("- ") and ": " in s:
            langs.append(s.split(":", 1)[0].strip("- ").strip())
    routes = _bullets(_section(body, "Routes / pages (sample)"))
    if not routes:
        routes = _bullets(_section(body, "Pages / routes (sample)"))
    scripts = [m.group(1) for m in _NPM_SCRIPT.finditer(_section(body, "npm scripts"))]
    return FrontendScanSummary(
        repo_id=repo_id,
        vault_path=vault_path,
        branch=branch_m.group(1) if branch_m else "",
        commit=(commit_m.group(1)[:12] if commit_m else ""),
        languages=langs[:6],
        frameworks=frameworks[:4],
        npm_scripts=scripts[:10],
        routes=routes[:12],
        domain=_DOMAIN_BY_REPO.get(repo_id, "Frontend app"),
    )


def load_frontend_scan_summaries() -> list[FrontendScanSummary]:
    summaries: list[FrontendScanSummary] = []
    for vault_path, body in read_business_notes("Frontend"):
        summaries.append(parse_frontend_scan_note(vault_path, body))
    summaries.sort(key=lambda s: s.repo_id)
    return summaries


def summary_by_repo(summaries: list[FrontendScanSummary]) -> dict[str, FrontendScanSummary]:
    return {s.repo_id: s for s in summaries}


def is_mobile_legacy_repo(repo_id: str) -> bool:
    return repo_id.strip().lower() == "scrat/indra"


def frontend_repos_for_vault() -> list[FrontendRepo]:
    return [r for r in list_frontend_repos() if not is_mobile_legacy_repo(r.id)]
