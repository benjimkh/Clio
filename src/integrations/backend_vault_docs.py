"""Publish curated Filmnet/Backend/ vault guides from tier-1 scans + product model (0 LLM)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from src.config import CONFIG_DIR, vault_root_path
from src.integrations.backend_repos import BackendRepo, list_backend_repos
from src.integrations.business_scan_aggregate import (
    RepoScanSummary,
    _DOMAIN_BY_REPO,
    build_deterministic_overview,
    build_deterministic_system_map,
    dependency_edges,
    load_scan_summaries,
)
from src.integrations.business_vault import read_business_notes
from src.integrations.filmnet_product_model import (
    FILMNET_UX_BASELINE_FALLBACK,
    FILMNET_VOD_JOURNEYS,
    FILMNET_VIEWER_MODEL,
)
from src.integrations.vault_write_hooks import enqueue_graphify_after_write
from src.integrations.vault_writer import build_note, sha256_text, write_note

_BACKEND_PREFIX = "Filmnet/Backend"


def _load_topics_config() -> list[dict[str, Any]]:
    path = CONFIG_DIR / "backend_vault_topics.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else {}
    topics = data.get("topics") if isinstance(data, dict) else []
    return [t for t in topics if isinstance(t, dict) and t.get("id")]


def _repo_topic_map(topics: list[dict[str, Any]]) -> dict[str, str]:
    out: dict[str, str] = {}
    for topic in topics:
        tid = str(topic.get("id") or "")
        if tid in ("", "root", "architecture"):
            continue
        for repo_id in topic.get("repos") or []:
            out[str(repo_id)] = tid
    return out


def _summary_by_repo(summaries: list[RepoScanSummary]) -> dict[str, RepoScanSummary]:
    return {s.repo_id: s for s in summaries}


def _scan_link(summary: RepoScanSummary | None, repo_id: str) -> str:
    if summary and summary.vault_path:
        slug = Path(summary.vault_path).stem
        return f"[[{slug}]] · `{summary.vault_path}`"
    slug = repo_id.replace("/", "-")
    return f"`References/Business/Codebase/{slug}.md` _(scan pending)_"


def _repo_table_rows(
    repo_ids: list[str],
    by_repo: dict[str, RepoScanSummary],
) -> list[str]:
    rows = [
        "| Repo | Domain | Branch | Entrypoints | Vault scan |",
        "| --- | --- | --- | --- | --- |",
    ]
    for repo_id in repo_ids:
        s = by_repo.get(repo_id)
        domain = s.domain if s else "—"
        branch = f"`{s.branch}`" if s and s.branch else "—"
        eps = ", ".join(f"`{Path(e).name}`" for e in (s.entrypoints[:2] if s else [])) or "—"
        link = _scan_link(s, repo_id)
        rows.append(f"| `{repo_id}` | {domain} | {branch} | {eps} | {link} |")
    return rows


def _write_backend_doc(
    topic: str,
    filename: str,
    body: str,
    *,
    title: str,
    metadata: dict[str, str] | None = None,
) -> str:
    rel = f"{_BACKEND_PREFIX}/{topic}/{filename}"
    path = vault_root_path() / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    logical = f"backend-vault-docs/{topic}/{filename}"
    note = build_note(
        body,
        team="Backend",
        topic=topic,
        source_repo="clio",
        source_path=logical,
        source_sha=sha256_text(body),
        clio_mirror=False,
        title=title,
    )
    if metadata:
        extra = "".join(f"{k}: {v}\n" for k, v in metadata.items() if v)
        note = note.replace("clio_mirror:", f"{extra}clio_mirror:", 1)
    write_note(path, note)
    return rel


def _scan_bodies_by_repo(summaries: list[RepoScanSummary]) -> dict[str, str]:
    by_path = {s.vault_path: s.repo_id for s in summaries}
    out: dict[str, str] = {}
    for vault_path, body in read_business_notes("Codebase"):
        repo_id = by_path.get(vault_path)
        if repo_id:
            out[repo_id] = body
    return out


def _section_lines(body: str, heading: str, *, max_items: int = 14) -> list[str]:
    import re

    pattern = rf"^## {re.escape(heading)}\b.*?^(?=## |\Z)"
    match = re.search(pattern, body or "", re.M | re.S)
    if not match:
        return []
    section = match.group(0)
    lines: list[str] = []
    for line in section.splitlines():
        line = line.strip()
        if line.startswith("- `") and line.endswith("`"):
            lines.append(line[3:-1])
        elif line.startswith("- ") and not line.startswith("|"):
            val = line[2:].strip().strip("`")
            if val:
                lines.append(val)
        if line.startswith("Methods:"):
            continue
        if line and not line.startswith("#") and not line.startswith("|") and "`" not in line:
            if re.match(r"^[A-Za-z]\w+$", line):
                lines.append(line)
    return lines[:max_items]


def _repo_card_filename(repo_id: str) -> str:
    return f"Service-{repo_id.replace('/', '-')}.md"


def _repo_business_card(
    repo_id: str,
    topic: str,
    summary: RepoScanSummary | None,
    body: str,
) -> str:
    domain = summary.domain if summary else _DOMAIN_BY_REPO.get(repo_id, "Backend service")
    slug = repo_id.replace("/", "-")
    scan_wiki = f"[[{slug}]]" if summary else f"[[{slug}]] _(scan pending)_"
    lines = [
        f"# {repo_id}",
        "",
        f"**Domain:** {domain} · **Topic:** [[{topic}/README|{topic}]]",
        "",
        "## Filmnet role",
        "",
        _REPO_BUSINESS_BLURBS.get(repo_id, f"Backend service supporting Filmnet **{domain.lower()}**."),
        "",
        "## Tier-1 scan",
        "",
        f"- Full scan: {scan_wiki}",
        f"- Deep analyze: `./run.sh backend-analyze {repo_id}`",
        "",
    ]
    if summary:
        lines.extend(
            [
                f"- Branch: `{summary.branch}` · commit `{summary.commit}`",
                f"- Languages: {', '.join(summary.languages) or '—'}",
                f"- Deprecation signals: {summary.deprecation_signals} "
                + ("· see [[Deprecated-Services-Map]]" if summary.deprecation_signals else ""),
                "",
            ]
        )
    else:
        lines.extend(
            [
                "- _Clone/scan pending — run `./run.sh backend-clone` + `backend-scan` on VPN._",
                "",
            ]
        )
    if summary and summary.entrypoints:
        lines.extend(["## Entrypoints", ""])
        for ep in summary.entrypoints[:6]:
            lines.append(f"- `{ep}`")
        lines.append("")
    routes = _section_lines(body, "HTTP routes (sample)")
    if routes:
        lines.extend(["## HTTP routes (sample)", ""])
        for r in routes[:10]:
            lines.append(f"- `{r}`")
        lines.append("")
    grpc = _section_lines(body, "gRPC / Protobuf", max_items=16)
    if grpc:
        lines.extend(["## gRPC methods (sample)", ""])
        for g in grpc[:12]:
            lines.append(f"- `{g}`")
        lines.append("")
    if summary and summary.infra:
        lines.extend(["## Infrastructure", "", ", ".join(f"`{i}`" for i in summary.infra[:8]), "", ""])
    if summary and summary.cross_refs:
        lines.extend(["## Related services", ""])
        for ref in summary.cross_refs[:10]:
            ref_slug = ref.replace("/", "-")
            lines.append(f"- `{ref}` → [[Service-{ref_slug}]]")
        lines.append("")
    lines.extend(
        [
            "## See also",
            "",
            "- [[Product-Model-Backend]]",
            "- [[Journey-Map]]",
            "- [[Filmnet-System-Map]]",
            "",
        ]
    )
    return "\n".join(lines)


_REPO_BUSINESS_BLURBS: dict[str, str] = {
    "neptune/subscriptions": (
        "Owns **subscription plans, discounts, and entitlement policy** consumed by payment and client APIs. "
        "Legacy GUID discount shapes still appear in scans — coordinate with [[filmnet-vod-payment]]."
    ),
    "filmnet-vod/payment": (
        "Payment gateways (Saman, Mellat, Digipay, Cafe Bazaar, …), transaction lifecycle, "
        "**HasActiveSubscription** checks before playback, and **SSO subscription** workers "
        "(`SSOSubscription:*`, `ExecuteReadSSOAndCreateSubscriptionCron`). See "
        "[[SSO-And-Partner-Auth]] · [[Partner-SSO-Integrations]]."
    ),
    "filmnet-vod/filmnet.vod.subscription": (
        "VOD-facing subscription API layer; bridges clients to Neptune subscription domain."
    ),
    "scrat/scrat": (
        "Primary **catalog & client API** for Camila, Indra, and KMP — browse, detail, auth, packages."
    ),
    "scrat/recommendation-system": (
        "Recommendation feeds and ranking supporting home rails and discovery."
    ),
    "neptune/cdn-manager": (
        "Origin packaging, file analyze, MP4/HLS metadata — upstream of edge playback URLs."
    ),
    "neptune/edge-manager": "Edge distribution and URL generation close to subscribers.",
    "neptune/precache-manager": "Warm-cache / precache orchestration for popular assets.",
    "neptune/vast": "VAST ad decisioning and insertion for AVOD surfaces.",
    "filmnet-vod/watchstat": "Watch history and **continue watching** state for apps and web.",
    "neptune/user-activity": "User activity events for product analytics pipelines.",
    "filmnet-vod/iplocator": "Geo / ISP hints for entitlement, CDN, and compliance.",
    "neptune/notification-management": "Push and notification dispatch to mobile clients.",
    "filmnet-vod/thirdpartydataservice": "Exports catalog/usage data to external partners.",
    "filmnet-vod/filmnetvodtools": "Internal VOD admin utilities and ops tooling.",
    "filmnet-vod/filmnet-bot": "Automation bot integrating with catalog and recommendations.",
    "filmnet-vod/edge-monitoring": "Streaming ops monitoring and health signals.",
    "neptune/backofficeapigateway": "BFF/gateway for backoffice admin clients.",
    "neptune/grpc-contract": "Shared protobuf contracts across Neptune services.",
    "neptune/precache-agent": "Edge precache worker agent.",
    "neptune/cdndasbord": "CDN operator dashboard (legacy spelling in repo name).",
    "neptune/cdn-monitoring-manager": "CDN monitoring control plane.",
    "neptune/ga4worker": "Google Analytics 4 export worker.",
    "filmnet-vod/intrack-worker": "Intrack marketing automation worker.",
    "filmnet-vod/bulkactions": "Bulk CMS/admin actions on catalog entities.",
    "filmnet-vod/iplocator-panel": "Admin UI for geo/ISP rules.",
    "filmnet-vod/admin-panel": "VOD admin panel backend.",
    "scrat/indra": "Legacy Indra-specific backend paths (prefer KMP for new work).",
}


_JOURNEYS: tuple[dict[str, Any], ...] = (
    {
        "file": "Journey-Subscribe.md",
        "title": "Subscribe & rent",
        "surfaces": "Camila · Indra · KMP",
        "repos": (
            "scrat/scrat",
            "neptune/subscriptions",
            "filmnet-vod/payment",
            "filmnet-vod/filmnet.vod.subscription",
        ),
        "narrative": (
            "User picks a package on web or app → client calls **scrat** for catalog context → "
            "**payment** creates transaction → **subscriptions** records entitlement → "
            "playback APIs check active subscription before CDN URLs."
        ),
    },
    {
        "file": "Journey-Browse-Detail.md",
        "title": "Browse & content detail",
        "surfaces": "Camila · Indra · KMP · Carla",
        "repos": ("scrat/scrat", "scrat/recommendation-system"),
        "narrative": (
            "Home rails, search, genres, and title detail pages are served from **scrat** with "
            "optional **recommendation-system** shelves. No UGC upload — catalog is editorial/CMS."
        ),
    },
    {
        "file": "Journey-Watch-Playback.md",
        "title": "Watch & playback",
        "surfaces": "Camila (video.js) · Indra/KMP (ExoPlayer) · Carla (MP4)",
        "repos": (
            "scrat/scrat",
            "neptune/cdn-manager",
            "neptune/edge-manager",
            "neptune/vast",
            "filmnet-vod/payment",
        ),
        "narrative": (
            "Entitled user requests play URL → scrat/CDN stack returns HLS/MP4 → "
            "**vast** may insert ads on AVOD → players use ExoPlayer or video.js."
        ),
    },
    {
        "file": "Journey-Continue-Watching.md",
        "title": "Continue watching & library",
        "surfaces": "All clients",
        "repos": ("filmnet-vod/watchstat", "neptune/user-activity", "scrat/scrat"),
        "narrative": (
            "**watchstat** stores progress; home **Continue Watching** rails read this state via scrat APIs."
        ),
    },
    {
        "file": "Journey-Cinema-Online.md",
        "title": "Cinema online (tickets)",
        "surfaces": "Camila · apps",
        "repos": ("scrat/scrat", "neptune/subscriptions", "filmnet-vod/payment"),
        "narrative": "Ticket purchase flow parallels SVOD but separate product surface — confirm in scrat controllers.",
    },
    {
        "file": "Journey-Notifications.md",
        "title": "Push & notifications",
        "surfaces": "Indra · KMP",
        "repos": ("neptune/notification-management", "scrat/scrat"),
        "narrative": "Campaign and transactional push via **notification-management**; deep links resolved in clients.",
    },
    {
        "file": "Journey-Ads-VAST.md",
        "title": "Advertising (VAST)",
        "surfaces": "Camila · Indra · KMP (AVOD)",
        "repos": ("neptune/vast", "neptune/cdn-manager", "scrat/scrat"),
        "narrative": "AVOD sessions request VAST decision before or during playback.",
    },
    {
        "file": "Journey-Map.md",
        "title": "Journey map (index)",
        "repos": (),
        "narrative": "",
    },
)


def _journey_map_index() -> str:
    lines = [
        "# Filmnet user journeys → backend",
        "",
        "Maps **subscriber journeys** on Filmnet.ir and apps to backend repos. "
        "Tier-1 from scans + product model — not a product spec.",
        "",
        "See [[Product-Model-Backend]] · [[Client-Surface-Map]] · [[Glossary]].",
        "",
        "| Journey | Surfaces | Backend repos |",
        "| --- | --- | --- |",
    ]
    for j in _JOURNEYS:
        if j["file"] == "Journey-Map.md":
            continue
        repos = ", ".join(f"`{r}`" for r in j.get("repos", ()))
        surfaces = j.get("surfaces", "—")
        title = j["title"]
        fname = j["file"].removesuffix(".md")
        lines.append(f"| [[{fname}|{title}]] | {surfaces} | {repos} |")
    lines.append("")
    return "\n".join(lines)


def _journey_doc(journey: dict[str, Any], by_repo: dict[str, RepoScanSummary]) -> str:
    if journey["file"] == "Journey-Map.md":
        return _journey_map_index()
    lines = [
        f"# {journey['title']}",
        "",
        str(journey.get("narrative", "")),
        "",
        f"**Surfaces:** {journey.get('surfaces', '—')}",
        "",
        "## Backend services",
        "",
    ]
    for repo_id in journey.get("repos", ()):
        s = by_repo.get(repo_id)
        slug = repo_id.replace("/", "-")
        card = f"[[Service-{slug}]]"
        domain = s.domain if s else _DOMAIN_BY_REPO.get(repo_id, "—")
        lines.append(f"- {card} (`{repo_id}`) — {domain}")
    lines.extend(
        [
            "",
            "## Related journeys",
            "",
            "- [[Journey-Map]]",
            "- [[Product-Model-Backend]]",
            "",
        ]
    )
    return "\n".join(lines)


def _filmnet_svod_model_doc() -> str:
    return "\n".join(
        [
            "# Filmnet SVOD business model (backend view)",
            "",
            FILMNET_VIEWER_MODEL.strip(),
            "",
            FILMNET_UX_BASELINE_FALLBACK.strip(),
            "",
            FILMNET_VOD_JOURNEYS.strip(),
            "",
            "## What backend does *not* own",
            "",
            "- **Editorial CMS** (Anil, Anouk, V2 admin) — publishes catalog; scrat serves it.",
            "- **Client UX** — [[Mobile/New/README]] · Frontend repos.",
            "- **UGC / creator upload** — out of scope unless explicitly requested.",
            "",
            "## Revenue paths (backend)",
            "",
            "| Path | Primary repos |",
            "| --- | --- |",
            "| SVOD packages | [[Service-neptune-subscriptions]] · [[Service-filmnet-vod-payment]] |",
            "| Rent / TVOD | payment + scrat |",
            "| Cinema online | scrat + subscriptions |",
            "| AVOD + ads | [[Service-neptune-vast]] |",
            "",
        ]
    )


def _glossary_doc() -> str:
    terms = [
        ("SVOD", "Subscription video on demand — monthly packages on Filmnet."),
        ("AVOD", "Ad-supported streaming; VAST integration via neptune/vast."),
        ("Entitlement", "Active subscription or rental unlocking playback — neptune/subscriptions + payment."),
        ("Scrat", "Core catalog & public API monolith (`scrat/scrat`)."),
        ("Neptune", "Service group for CDN, subscriptions, notifications, edge."),
        ("VAST", "Video ad serving template — neptune/vast."),
        ("Continue watching", "Resume position — filmnet-vod/watchstat."),
        ("Camila", "filmnet.ir web client — not in backend repo set."),
        ("Indra", "Legacy Android/TV — see [[Mobile/Legacy/README]]; backend `scrat/indra`."),
        ("KMP", "Filmnet-KMP rewrite — consumes same scrat APIs as Camila."),
    ]
    lines = [
        "# Backend glossary",
        "",
        "Terms for consult, feature bake, and vault search. Link to [[Product-Model-Backend]] first.",
        "",
        "| Term | Meaning |",
        "| --- | --- |",
    ]
    for term, meaning in terms:
        lines.append(f"| **{term}** | {meaning} |")
    lines.append("")
    return "\n".join(lines)


def _client_surface_map(by_repo: dict[str, RepoScanSummary]) -> str:
    return "\n".join(
        [
            "# Client surfaces → backend",
            "",
            "| Surface | Where | Primary backend | Playback |",
            "| --- | --- | --- | --- |",
            "| **Camila** | filmnet.ir | [[Service-scrat-scrat]] | video.js + CDN stack |",
            "| **Indra** | Android / TV | [[Service-scrat-scrat]] (+ legacy [[Service-scrat-indra]]) | ExoPlayer |",
            "| **KMP** | iOS / multi | [[Service-scrat-scrat]] | shared player module |",
            "| **Carla** | tv.filmnet.ir | [[Service-scrat-scrat]] | MP4 web |",
            "| **Admin** | internal | [[Service-filmnet-vod-filmnetvodtools]] · panels | — |",
            "",
            "Full UX baseline: [[Product-Model-Backend]]. Mobile docs: [[Mobile/New/README]].",
            "",
        ]
    )


def _domain_index(summaries: list[RepoScanSummary]) -> str:
    domains: dict[str, list[str]] = {}
    for repo in list_backend_repos():
        domains.setdefault(_DOMAIN_BY_REPO.get(repo.id, "Backend service"), []).append(repo.id)
    for s in summaries:
        domains.setdefault(s.domain, [])
        if s.repo_id not in domains[s.domain]:
            domains[s.domain].append(s.repo_id)
    lines = [
        "# Backend domains index",
        "",
        "All **28** registered repos grouped by product domain. "
        "Scanned: {}/{}.".format(len(summaries), len(list_backend_repos())),
        "",
    ]
    for domain in sorted(domains.keys()):
        lines.append(f"## {domain}")
        lines.append("")
        for repo_id in domains[domain]:
            slug = repo_id.replace("/", "-")
            lines.append(f"- [[Service-{slug}]] (`{repo_id}`)")
        lines.append("")
    return "\n".join(lines)


def _hub_readme(topics: list[dict[str, Any]], summaries: list[RepoScanSummary]) -> str:
    scanned = len(summaries)
    total = len(list_backend_repos())
    lines = [
        "# Filmnet backend documentation",
        "",
        "Curated backend corpus for Clio consult, feature bake, and vault browse — "
        "mirrors the **Mobile → New** pattern (topic guides + links to tier-1 scans).",
        "",
        f"**{scanned}/{total}** repos have tier-1 scans under "
        "`References/Business/Codebase/`. Refresh: `./run.sh backend-vault-docs`.",
        "",
        "See also [[Filmnet-System-Map]] · [[Filmnet-Business-Overview]] · "
        "[[Deprecated-Services-Map]] · [[Codebase-Index]].",
        "",
        "## Topics",
        "",
        "| Topic | Guide |",
        "| --- | --- |",
    ]
    topic_links = {
        "architecture": "[[Product-Model-Backend]] · [[Service-Topology]] · [[Journey-Map]] · [[Glossary]]",
        "subscriptions": "[[Entitlement-Flow]] · [[SSO-And-Partner-Auth]] · [[Journey-Subscribe]]",
        "catalog-api": "[[Client-API-Surface]] · [[Journey-Browse-Detail]]",
        "streaming-cdn": "[[CDN-And-Playback]] · [[Journey-Watch-Playback]]",
        "playback-analytics": "[[Journey-Continue-Watching]]",
        "integrations": "[[Journey-Notifications]]",
        "operations": "admin & bots",
    }
    for topic in topics:
        tid = str(topic["id"])
        if tid == "root":
            continue
        title = str(topic.get("title") or tid)
        link = topic_links.get(tid, f"[[{tid}/README|{title}]]")
        lines.append(f"| {title} | {link} |")
    lines.extend(
        [
            "",
            "## Commands",
            "",
            "- `./run.sh backend-clone` — clone/pull backend repos",
            "- `./run.sh backend-scan` — tier-1 scan → `References/Business/Codebase/`",
            "- `./run.sh backend-vault-docs` — regenerate this tree",
            "- `./run.sh backend-analyze <group/name>` — 14B deep dive → scan note",
            "- `./run.sh codebase-sync` — clone + scan + vault docs + graphify",
            "",
            "## Journeys & reference",
            "",
            "- [[Journey-Map]] — user journeys → backend repos",
            "- [[Glossary]] · [[Client-Surface-Map]] · [[Domain-Index]]",
            "- [[Filmnet-SVOD-Model]] — business model (backend lens)",
            "",
        ]
    )
    return "\n".join(lines)


def _architecture_product_model() -> str:
    return "\n".join(
        [
            "# Backend & Filmnet product model",
            "",
            "How **backend services** support Filmnet.ir and client apps (Camila, Indra, KMP, Carla). "
            "Tier-1 only — validate with owners before changing entitlement or payment flows.",
            "",
            FILMNET_VIEWER_MODEL.strip(),
            "",
            FILMNET_VOD_JOURNEYS.strip(),
            "",
            "## Backend vs clients",
            "",
            "| Layer | Owns | Examples in this vault |",
            "| --- | --- | --- |",
            "| **Client apps** | UX, players, offline | [[Mobile/New/README]] (KMP) · Frontend repos |",
            "| **Catalog & API** | Browse, detail, auth tokens | [[catalog-api/README]] · `scrat/scrat` |",
            "| **Entitlement** | Packages, plans, discounts | [[subscriptions/README]] |",
            "| **Streaming** | CDN, edge, ads (VAST) | [[streaming-cdn/README]] |",
            "| **Playback state** | Continue watching, history | [[playback-analytics/README]] |",
            "| **Integrations** | Push, exports, bots | [[integrations/README]] |",
            "",
            "**CMS / editorial** content enters via admin surfaces (Anil, Anouk) — not in the 17-repo scan set.",
            "",
        ]
    )


def _architecture_topology(summaries: list[RepoScanSummary]) -> str:
    body = "\n".join(
        [
            "# Service topology (scan-derived)",
            "",
            "Cross-repo edges and domains from tier-1 backend scans. "
            "For deprecation hotspots see [[Deprecated-Services-Map]].",
            "",
            build_deterministic_system_map(summaries),
            "",
        ]
    )
    return body


def _topic_readme(
    topic_id: str,
    title: str,
    repo_ids: list[str],
    by_repo: dict[str, RepoScanSummary],
    *,
    purpose: str,
    journeys: list[str],
) -> str:
    lines = [
        f"# {title}",
        "",
        purpose,
        "",
        "## Filmnet journeys served",
        "",
        *[f"- {j}" for j in journeys],
        "",
        "## Repositories",
        "",
        *_repo_table_rows(repo_ids, by_repo),
        "",
        "## Related",
        "",
        "- [[../root/README|Backend hub]]",
        "- [[../architecture/Product-Model-Backend]]",
        "- [[Filmnet-System-Map]]",
        "",
    ]
    return "\n".join(lines)


_TOPIC_COPY: dict[str, dict[str, Any]] = {
    "subscriptions": {
        "purpose": (
            "Subscription packages, payment gateways, discount policies, and entitlement checks "
            "that unlock catalog content on Filmnet.ir and apps."
        ),
        "journeys": [
            "Subscribe / rent — packages and payment (`filmnet-vod/payment`)",
            "Partner SSO — Tapsi, Bale, Homa/OEM channels (`SSO-And-Partner-Auth`)",
            "Plan-specific discounts and legacy GUID compatibility (`neptune/subscriptions`)",
            "VOD subscription edge APIs (`filmnet-vod/filmnet.vod.subscription`)",
        ],
        "extra": "Entitlement-Flow",
        "extra_sso": True,
    },
    "catalog-api": {
        "purpose": (
            "Public and internal APIs for catalog browse, content detail, search, and recommendations "
            "consumed by Camila, Indra, KMP, and Carla."
        ),
        "journeys": [
            "Browse & discover — home, categories, search, content detail",
            "Authentication and session payloads for clients",
            "Recommendation feeds (`scrat/recommendation-system`)",
        ],
        "extra": "Client-API-Surface",
    },
    "streaming-cdn": {
        "purpose": (
            "Video packaging, CDN orchestration, edge delivery, precache, and VAST ad insertion "
            "for HLS/MP4 playback on web and ExoPlayer clients."
        ),
        "journeys": [
            "Watch — HLS/MP4, subtitles, adaptive streaming",
            "CDN file analyze and edge URL generation",
            "Advertising (VAST) where configured",
        ],
        "extra": "CDN-And-Playback",
    },
    "playback-analytics": {
        "purpose": (
            "Watch history, continue-watching, geo/ISP context, and user-activity signals "
            "for product analytics and personalization."
        ),
        "journeys": [
            "Continue & library — history, bookmarks, profiles",
            "Geo / ISP hints for entitlement and CDN routing",
            "Activity events for ops and product",
        ],
        "extra": None,
    },
    "integrations": {
        "purpose": (
            "Outbound notifications, third-party data export, and automation bots "
            "that connect backend domains to external systems."
        ),
        "journeys": [
            "Push and notification management",
            "Third-party analytics/export pipelines",
            "Internal bot workflows",
        ],
        "extra": None,
    },
    "operations": {
        "purpose": (
            "Internal admin tooling, VOD ops utilities, and support automation "
            "used by engineering and operations — not end-user surfaces."
        ),
        "journeys": [
            "VOD admin & reporting (`filmnet-vod/filmnetvodtools`)",
            "Automation bots tied to catalog/API (`filmnet-vod/filmnet-bot`)",
        ],
        "extra": None,
    },
}


def _subscriptions_flow(by_repo: dict[str, RepoScanSummary]) -> str:
    subs = by_repo.get("neptune/subscriptions")
    pay = by_repo.get("filmnet-vod/payment")
    lines = [
        "# Entitlement & payment flow (scan-inferred)",
        "",
        "High-level path from package selection to playable content. "
        "Confirm with subscription and payment owners before migrations.",
        "",
        "```mermaid",
        "flowchart LR",
        "  Client[Camila / Indra / KMP] --> Scrat[scrat/scrat API]",
        "  Scrat --> Subs[neptune/subscriptions]",
        "  Scrat --> Pay[filmnet-vod/payment]",
        "  Subs --> Pay",
        "  Pay --> Entitled[Entitled catalog]",
        "  Entitled --> CDN[neptune/cdn-manager]",
        "```",
        "",
        "## Key repos",
        "",
    ]
    for repo_id in ("neptune/subscriptions", "filmnet-vod/payment", "filmnet-vod/filmnet.vod.subscription"):
        s = by_repo.get(repo_id)
        if not s:
            continue
        lines.append(f"### `{repo_id}`")
        lines.append(f"- Vault: {_scan_link(s, repo_id)}")
        if s.entrypoints:
            lines.append(f"- Entrypoints: {', '.join(f'`{e}`' for e in s.entrypoints[:4])}")
        if s.cross_refs:
            lines.append(f"- Talks to: {', '.join(f'`{r}`' for r in s.cross_refs[:6])}")
        lines.append("")
    if subs and subs.deprecation_signals:
        lines.append(
            f"> **Legacy signals:** `{subs.repo_id}` has {subs.deprecation_signals} deprecation markers — "
            "see [[Deprecated-Services-Map]]."
        )
    if pay and pay.deprecation_signals:
        lines.append(
            f"> **Legacy signals:** `{pay.repo_id}` has {pay.deprecation_signals} deprecation markers."
        )
    lines.append("")
    return "\n".join(lines)


def _catalog_api_surface(by_repo: dict[str, RepoScanSummary]) -> str:
    scrat = by_repo.get("scrat/scrat")
    rec = by_repo.get("scrat/recommendation-system")
    lines = [
        "# Client API surface (scan-inferred)",
        "",
        "`scrat/scrat` is the primary **catalog & client API** backend for Filmnet clients. "
        "Use tier-1 scan notes for controllers/gRPC; run `./run.sh backend-analyze scrat/scrat` for 14B depth.",
        "",
    ]
    if scrat:
        lines.extend(
            [
                "## scrat/scrat",
                "",
                f"- Vault: {_scan_link(scrat, scrat.repo_id)}",
                f"- Languages: {', '.join(scrat.languages) or '—'}",
                f"- Entrypoints: {', '.join(f'`{e}`' for e in scrat.entrypoints[:6]) or '—'}",
                f"- Cross-refs: {', '.join(f'`{r}`' for r in scrat.cross_refs[:8]) or '—'}",
                "",
            ]
        )
    if rec:
        lines.extend(
            [
                "## scrat/recommendation-system",
                "",
                f"- Vault: {_scan_link(rec, rec.repo_id)}",
                f"- Entrypoints: {', '.join(f'`{e}`' for e in rec.entrypoints[:4]) or '—'}",
                "",
            ]
        )
    lines.extend(
        [
            "## Product surfaces",
            "",
            "| Surface | Backend dependency |",
            "| --- | --- |",
            "| Camila (web) | Browse, detail, packages via scrat + payment |",
            "| Indra / KMP | Same APIs + ExoPlayer URLs from CDN stack |",
            "| Carla (TV web) | Simpler MP4 paths |",
            "",
        ]
    )
    return "\n".join(lines)


def _sso_partner_auth_doc(by_repo: dict[str, RepoScanSummary]) -> str:
    """Partner SSO and OEM subscription flows — intake/consult reference."""
    pay = by_repo.get("filmnet-vod/payment")
    subs = by_repo.get("neptune/subscriptions")
    scrat = by_repo.get("scrat/scrat")
    lines = [
        "# SSO & partner authentication",
        "",
        "How **third-party and OEM partners** authenticate Filmnet users and attach **subscription "
        "entitlement**. Tier-1 vault synthesis — validate active partners with product before cutover.",
        "",
        "## Intake routing (Jira tasks)",
        "",
        "| Topic | Primary owner | Vault start |",
        "| --- | --- | --- |",
        "| Partner SSO login (web) | **Frontend** (Camila) + **Backend** payment | "
        "[[Partner-SSO-Integrations]] · this note |",
        "| SSO subscription creation / cron | **Backend** `filmnet-vod/payment` | "
        "[[filmnet-vod-payment]] · [[Service-filmnet-vod-payment]] |",
        "| Entitlement after SSO | **Backend** `neptune/subscriptions` | "
        "[[neptune-subscriptions]] · [[Entitlement-Flow]] |",
        "| Mobile / KMP SSO or OEM flavor | **Mobile** | [[../Mobile/development/INTAKE-ROUTING]] |",
        "| New partner (DONE, Tapsi, Bale, Homa, …) | **Product** + affected surface | "
        "[[Partner-Products-Index]] |",
        "",
        "## Known partner SSO surfaces (production history)",
        "",
        "| Partner | Client surface | Callback / route (web) | Backend touchpoints |",
        "| --- | --- | --- | --- |",
        "| **Tapsi** | Camila (`scrat/camila`) | `/sso/tapsi` | `scrat/scrat` auth · "
        "`filmnet-vod/payment` SSO worker |",
        "| **Bale** | Camila | `/sso/bale` | Same; Bale bot via `filmnet-vod/filmnet-bot` |",
        "| **Homa / Huma** | Android OEM (`scrat/indra`, KMP) | Store flavor | Standard entitlement path |",
        "| **DONE** | Confirm with product | TBD — partner/OEM SSO | [[Partner-Products-Index#DONE]] |",
        "",
        "## Backend services",
        "",
    ]
    for repo_id, summary in [
        ("filmnet-vod/payment", pay),
        ("neptune/subscriptions", subs),
        ("scrat/scrat", scrat),
    ]:
        scan = _scan_link(summary, repo_id)
        lines.append(f"### `{repo_id}`")
        lines.append("")
        lines.append(f"- Vault: {scan}")
        if repo_id == "filmnet-vod/payment":
            lines.extend(
                [
                    "- Config: `SSOSubscription:*`, "
                    "`CronExpressions:ExecuteReadSSOAndCreateSubscriptionCron`",
                    "- SSO subscription cron provisions Neptune subscription rows",
                    "",
                ]
            )
        elif repo_id == "neptune/subscriptions":
            lines.extend(
                [
                    "- Plan/discount policy and entitlement after payment or SSO provisioning",
                    "",
                ]
            )
        else:
            lines.extend(
                [
                    "- Client auth, login/register/SSO routes for web and apps",
                    "",
                ]
            )
    lines.extend(
        [
            "## Web client rules (Camila)",
            "",
            "- SSO callbacks: `/sso/tapsi`, `/sso/bale` — validate OAuth **state**",
            "- Do not gate SSO on `sessionStorage` alone (new-tab logout bug on Camila)",
            "- Scan: [[scrat-camila]]",
            "",
            "## Typical journey",
            "",
            "Partner/OEM login → callback → scrat session → payment SSO worker → "
            "subscriptions entitlement → playback allowed.",
            "",
            "## Intake open questions",
            "",
            "Partner name, client surface, symptom, staging vs production keys.",
            "",
            "## See also",
            "",
            "- [[Partner-SSO-Integrations]] · [[Partner-Products-Index]] · [[Intake-Knowledge-Index]]",
            "- [[Journey-Subscribe]] · [[Entitlement-Flow]]",
            "",
        ]
    )
    return "\n".join(lines)


def _cdn_playback(by_repo: dict[str, RepoScanSummary]) -> str:
    lines = [
        "# CDN & playback pipeline (scan-inferred)",
        "",
        "Streaming repos work together to deliver playable URLs and ops visibility.",
        "",
        "| Stage | Repo | Role |",
        "| --- | --- | --- |",
    ]
    roles = [
        ("neptune/cdn-manager", "Origin analyze, packaging, MP4/HLS metadata"),
        ("neptune/edge-manager", "Edge distribution"),
        ("neptune/precache-manager", "Precache warm-up"),
        ("neptune/vast", "Ad insertion (VAST)"),
        ("filmnet-vod/edge-monitoring", "Ops monitoring"),
    ]
    for repo_id, role in roles:
        s = by_repo.get(repo_id)
        scan = _scan_link(s, repo_id) if s else "_(not scanned)_"
        lines.append(f"| `{repo_id}` | {role} | {scan} |")
    lines.extend(["", "## Cross-repo edges (sample)", ""])
    summaries = [by_repo[r] for r, _ in roles if r in by_repo]
    for src, dst in dependency_edges(summaries)[:15]:
        lines.append(f"- `{src}` → `{dst}`")
    lines.append("")
    return "\n".join(lines)


def publish_backend_vault_docs() -> dict[str, Any]:
    """Regenerate Filmnet/Backend/ topic guides. Returns summary for CLI."""
    topics = _load_topics_config()
    summaries = load_scan_summaries()
    by_repo = _summary_by_repo(summaries)
    written: list[str] = []

    written.append(
        _write_backend_doc(
            "root",
            "README.md",
            _hub_readme(topics, summaries),
            title="Backend documentation hub",
        )
    )
    written.append(
        _write_backend_doc(
            "architecture",
            "Product-Model-Backend.md",
            _architecture_product_model(),
            title="Backend product model",
        )
    )
    written.append(
        _write_backend_doc(
            "architecture",
            "Service-Topology.md",
            _architecture_topology(summaries),
            title="Service topology",
        )
    )
    written.append(
        _write_backend_doc(
            "architecture",
            "Filmnet-SVOD-Model.md",
            _filmnet_svod_model_doc(),
            title="Filmnet SVOD model",
        )
    )
    written.append(
        _write_backend_doc(
            "architecture",
            "Glossary.md",
            _glossary_doc(),
            title="Backend glossary",
        )
    )
    written.append(
        _write_backend_doc(
            "architecture",
            "Client-Surface-Map.md",
            _client_surface_map(by_repo),
            title="Client surface map",
        )
    )
    written.append(
        _write_backend_doc(
            "architecture",
            "Domain-Index.md",
            _domain_index(summaries),
            title="Domain index",
        )
    )
    for journey in _JOURNEYS:
        written.append(
            _write_backend_doc(
                "architecture",
                str(journey["file"]),
                _journey_doc(journey, by_repo),
                title=str(journey["title"]),
            )
        )

    topic_map = _repo_topic_map(topics)
    bodies = _scan_bodies_by_repo(summaries)
    for repo in list_backend_repos():
        repo_id = repo.id
        topic = topic_map.get(repo_id, "operations")
        summary = by_repo.get(repo_id)
        body = bodies.get(repo_id, "")
        fname = _repo_card_filename(repo_id)
        written.append(
            _write_backend_doc(
                topic,
                fname,
                _repo_business_card(repo_id, topic, summary, body),
                title=repo_id,
                metadata={"backend_repo_id": repo_id},
            )
        )

    for topic in topics:
        tid = str(topic.get("id") or "")
        if tid in ("root", "architecture"):
            continue
        meta = _TOPIC_COPY.get(tid, {})
        repo_ids = [str(r) for r in (topic.get("repos") or [])]
        written.append(
            _write_backend_doc(
                tid,
                "README.md",
                _topic_readme(
                    tid,
                    str(topic.get("title") or tid),
                    repo_ids,
                    by_repo,
                    purpose=str(meta.get("purpose") or f"Backend services — {tid}."),
                    journeys=list(meta.get("journeys") or []),
                ),
                title=str(topic.get("title") or tid),
            )
        )
        extra = meta.get("extra")
        if extra == "Entitlement-Flow":
            written.append(
                _write_backend_doc(
                    tid,
                    "Entitlement-Flow.md",
                    _subscriptions_flow(by_repo),
                    title="Entitlement flow",
                )
            )
        if meta.get("extra_sso"):
            written.append(
                _write_backend_doc(
                    tid,
                    "SSO-And-Partner-Auth.md",
                    _sso_partner_auth_doc(by_repo),
                    title="SSO and partner auth",
                )
            )
        if extra == "Client-API-Surface":
            written.append(
                _write_backend_doc(
                    tid,
                    "Client-API-Surface.md",
                    _catalog_api_surface(by_repo),
                    title="Client API surface",
                )
            )
        if extra == "CDN-And-Playback":
            written.append(
                _write_backend_doc(
                    tid,
                    "CDN-And-Playback.md",
                    _cdn_playback(by_repo),
                    title="CDN and playback",
                )
            )

    hook = enqueue_graphify_after_write(vault_path=_BACKEND_PREFIX, source="backend_vault_docs")
    return {
        "ok": True,
        "written": len(written),
        "paths": written,
        "scans": len(summaries),
        "graphify": hook,
    }
