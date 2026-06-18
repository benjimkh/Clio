"""Aggregate tier-1 backend scan vault notes — deterministic, no LLM."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from src.integrations.backend_repos import BackendRepo, list_backend_repos
from src.integrations.business_vault import read_business_notes

_BRANCH = re.compile(r"^- Branch: `([^`]+)`", re.M)
_COMMIT = re.compile(r"^- Commit: `([^`]+)`", re.M)
_BULLET = re.compile(r"^- `([^`]+)`", re.M)
_DEPREC_COUNT = re.compile(r"^\| [^|]+ \| [^|]+ \| (\d+) \|", re.M)
_REPO_HEADER = re.compile(r"^# Backend scan: (.+)$", re.M)

# Heuristic product domains from repo id (scans-only — no Filmnet-KB).
_DOMAIN_BY_REPO: dict[str, str] = {
    "neptune/subscriptions": "Subscription & entitlement",
    "filmnet-vod/filmnet.vod.subscription": "Subscription & entitlement (VOD)",
    "filmnet-vod/payment": "Payment & billing",
    "scrat/scrat": "Core catalog & client API",
    "scrat/recommendation-system": "Recommendations",
    "neptune/cdn-manager": "Streaming & CDN",
    "neptune/edge-manager": "Streaming & CDN (edge)",
    "neptune/precache-manager": "Streaming & CDN (precache)",
    "filmnet-vod/edge-monitoring": "Streaming ops & monitoring",
    "neptune/vast": "Advertising (VAST)",
    "neptune/notification-management": "Notifications",
    "neptune/user-activity": "User activity & analytics",
    "filmnet-vod/watchstat": "Watch history & resume",
    "filmnet-vod/iplocator": "Geo / ISP context",
    "filmnet-vod/thirdpartydataservice": "Third-party data export",
    "filmnet-vod/filmnetvodtools": "VOD admin & tooling",
    "filmnet-vod/filmnet-bot": "Bot / automation",
    "neptune/backofficeapigateway": "Backoffice API gateway",
    "neptune/grpc-contract": "gRPC contracts (shared)",
    "neptune/precache-agent": "Streaming & CDN (precache agent)",
    "neptune/cdndasbord": "CDN dashboard",
    "neptune/cdn-monitoring-manager": "CDN monitoring",
    "neptune/ga4worker": "Analytics export (GA4)",
    "filmnet-vod/intrack-worker": "Marketing / Intrack worker",
    "filmnet-vod/bulkactions": "Bulk admin actions",
    "filmnet-vod/iplocator-panel": "Geo / ISP admin panel",
    "filmnet-vod/admin-panel": "VOD admin panel",
    "scrat/indra": "Legacy mobile backend (Indra)",
}


@dataclass
class RepoScanSummary:
    repo_id: str
    vault_path: str
    branch: str = ""
    commit: str = ""
    languages: list[str] = field(default_factory=list)
    entrypoints: list[str] = field(default_factory=list)
    cross_refs: list[str] = field(default_factory=list)
    infra: list[str] = field(default_factory=list)
    deprecation_signals: int = 0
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
    for repo in list_backend_repos():
        if repo.vault_slug() == slug:
            return repo.id
    return slug.replace("-", "/")


def parse_scan_note(vault_path: str, body: str) -> RepoScanSummary:
    repo_id = _repo_id_from_vault(vault_path, body)
    branch_m = _BRANCH.search(body)
    commit_m = _COMMIT.search(body)
    tech = _section(body, "Technology")
    langs = []
    for line in (tech or "").splitlines():
        if line.startswith("- ") and ": " in line:
            langs.append(line.split(":", 1)[0].strip("- ").strip())
    dep_section = _section(body, "Deprecated / legacy signals")
    dep_count = 0
    if dep_section:
        rows = re.findall(r"^\| [^|]+ \|", dep_section, re.M)
        dep_count = max(0, len(rows) - 1)  # minus header
    infra_lines = _bullets(_section(body, "Infrastructure signals"))
    infra = [line.split(":")[0].strip() for line in infra_lines if ":" in line]
    return RepoScanSummary(
        repo_id=repo_id,
        vault_path=vault_path,
        branch=branch_m.group(1) if branch_m else "",
        commit=(commit_m.group(1)[:12] if commit_m else ""),
        languages=langs[:6],
        entrypoints=_bullets(_section(body, "Entrypoints"))[:8],
        cross_refs=_bullets(_section(body, "Cross-repo references"))[:12],
        infra=infra[:8],
        deprecation_signals=dep_count,
        domain=_DOMAIN_BY_REPO.get(repo_id, "Backend service"),
    )


def load_scan_summaries() -> list[RepoScanSummary]:
    summaries: list[RepoScanSummary] = []
    for vault_path, body in read_business_notes("Codebase"):
        summaries.append(parse_scan_note(vault_path, body))
    id_order = {r.id: i for i, r in enumerate(list_backend_repos())}
    summaries.sort(key=lambda s: id_order.get(s.repo_id, 999))
    return summaries


def dependency_edges(summaries: list[RepoScanSummary]) -> list[tuple[str, str]]:
    edges: list[tuple[str, str]] = []
    for s in summaries:
        for ref in s.cross_refs:
            edges.append((s.repo_id, ref))
    return sorted(set(edges))


def scans_only_context(summaries: list[RepoScanSummary], *, max_chars: int = 28_000) -> str:
    blocks: list[str] = []
    used = 0
    for s in summaries:
        block = (
            f"### `{s.repo_id}` ({s.branch} @ {s.commit})\n"
            f"- Domain: {s.domain}\n"
            f"- Vault: `{s.vault_path}`\n"
            f"- Languages: {', '.join(s.languages) or '—'}\n"
            f"- Entrypoints: {', '.join(f'`{e}`' for e in s.entrypoints[:4]) or '—'}\n"
            f"- Cross-refs: {', '.join(f'`{r}`' for r in s.cross_refs[:6]) or '—'}\n"
            f"- Infra: {', '.join(s.infra[:6]) or '—'}\n"
            f"- Deprecation signals: {s.deprecation_signals}\n"
        )
        if used + len(block) > max_chars:
            break
        blocks.append(block)
        used += len(block)
    return "\n".join(blocks)


def build_deterministic_system_map(summaries: list[RepoScanSummary]) -> str:
    lines = [
        "## System map (from scans)",
        "",
        "| Product domain | Repo | Branch | Entrypoints | Cross-repo deps | Deprecation signals |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for s in summaries:
        eps = ", ".join(f"`{Path(e).name}`" for e in s.entrypoints[:2]) if s.entrypoints else "—"
        refs = ", ".join(f"`{r}`" for r in s.cross_refs[:3]) if s.cross_refs else "—"
        lines.append(
            f"| {s.domain} | `{s.repo_id}` | `{s.branch}` | {eps} | {refs} | {s.deprecation_signals} |"
        )
    edges = dependency_edges(summaries)
    if edges:
        lines.extend(["", "## Cross-repo dependencies (scan-detected)", ""])
        for src, dst in edges[:40]:
            lines.append(f"- `{src}` → `{dst}`")
        if len(edges) > 40:
            lines.append(f"\n_+ {len(edges) - 40} more — see codebase scan notes._")
    domains: dict[str, list[str]] = {}
    for s in summaries:
        domains.setdefault(s.domain, []).append(s.repo_id)
    lines.extend(["", "## Domain grouping", ""])
    for domain, repos in sorted(domains.items()):
        lines.append(f"- **{domain}:** {', '.join(f'`{r}`' for r in repos)}")
    return "\n".join(lines)


def build_deterministic_overview(summaries: list[RepoScanSummary]) -> str:
    by_domain: dict[str, list[RepoScanSummary]] = {}
    for s in summaries:
        by_domain.setdefault(s.domain, []).append(s)

    lines = [
        "## Revenue & entitlement (scan-inferred)",
        "",
        "Repos touching subscription/payment (from scan paths + cross-refs only):",
        "",
    ]
    ent = [
        s
        for s in summaries
        if any(k in s.repo_id for k in ("subscription", "payment"))
        or any("payment" in r or "subscription" in r for r in s.cross_refs)
    ]
    for s in ent:
        lines.append(
            f"- `{s.repo_id}` — entrypoints: {', '.join(f'`{e}`' for e in s.entrypoints[:3]) or '—'}; "
            f"refs: {', '.join(f'`{r}`' for r in s.cross_refs[:4]) or '—'}"
        )

    lines.extend(["", "## Streaming & CDN (scan-inferred)", ""])
    stream = [s for s in summaries if "CDN" in s.domain or "Streaming" in s.domain]
    for s in stream:
        lines.append(f"- `{s.repo_id}` — infra: {', '.join(s.infra[:5]) or '—'}")

    lines.extend(["", "## Ads / VAST (scan-inferred)", ""])
    for s in summaries:
        if "vast" in s.repo_id.lower():
            lines.append(f"- `{s.repo_id}` — cross-refs: {', '.join(f'`{r}`' for r in s.cross_refs) or '—'}")

    lines.extend(["", "## Legacy / deprecation hotspots", ""])
    hot = sorted(summaries, key=lambda x: x.deprecation_signals, reverse=True)
    for s in hot[:5]:
        if s.deprecation_signals:
            lines.append(
                f"- `{s.repo_id}` — **{s.deprecation_signals}** signals · see [[Deprecated-Services-Map]]"
            )
    if not any(s.deprecation_signals for s in summaries):
        lines.append("- _(none flagged in tier-1 scan)_")

    lines.extend(
        [
            "",
            "## Gaps (not in backend scan set)",
            "",
            "- Client apps (Camila, Indra, KMP, Carla) — see [[Product-Model-Backend]] and [[Mobile/New/README]].",
            "- CMS / Anil / Anouk — editorial admin; not all repos scanned yet.",
            "- Run `./run.sh backend-clone` + `backend-scan` when on VPN for missing clones.",
            "",
        ]
    )
    return "\n".join(lines)
