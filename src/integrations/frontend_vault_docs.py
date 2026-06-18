"""Publish curated Filmnet/Frontend/ vault guides from tier-1 scans (0 LLM)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from src.config import CONFIG_DIR, vault_root_path
from src.integrations.frontend_repos import FrontendRepo, list_frontend_repos
from src.integrations.frontend_scan_aggregate import (
    FrontendScanSummary,
    frontend_repos_for_vault,
    is_mobile_legacy_repo,
    load_frontend_scan_summaries,
    summary_by_repo,
)
from src.integrations.business_vault import read_business_notes
from src.integrations.vault_write_hooks import enqueue_graphify_after_write
from src.integrations.vault_writer import build_note, sha256_text, write_note

_FRONTEND_PREFIX = "Filmnet/Frontend"


def _load_topics_config() -> list[dict[str, Any]]:
    path = CONFIG_DIR / "frontend_vault_topics.yaml"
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


def _scan_link(summary: FrontendScanSummary | None, repo_id: str) -> str:
    if summary and summary.vault_path:
        slug = Path(summary.vault_path).stem
        return f"[[{slug}]] · `{summary.vault_path}`"
    slug = repo_id.replace("/", "-")
    return f"`References/Business/Frontend/{slug}.md` _(scan pending)_"


def _write_frontend_doc(
    topic: str,
    filename: str,
    body: str,
    *,
    title: str,
    metadata: dict[str, str] | None = None,
) -> str:
    rel = f"{_FRONTEND_PREFIX}/{topic}/{filename}"
    path = vault_root_path() / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    logical = f"frontend-vault-docs/{topic}/{filename}"
    note = build_note(
        body,
        team="Frontend",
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


def _repo_table_rows(
    repo_ids: list[str],
    by_repo: dict[str, FrontendScanSummary],
) -> list[str]:
    rows = [
        "| Repo | Domain | Branch | Stack | Vault scan |",
        "| --- | --- | --- | --- | --- |",
    ]
    for repo_id in repo_ids:
        s = by_repo.get(repo_id)
        domain = s.domain if s else "—"
        branch = f"`{s.branch}`" if s and s.branch else "—"
        stack = ", ".join(s.frameworks[:2]) if s and s.frameworks else "—"
        link = _scan_link(s, repo_id)
        rows.append(f"| `{repo_id}` | {domain} | {branch} | {stack} | {link} |")
    return rows


def _scan_bodies_by_repo(summaries: list[FrontendScanSummary]) -> dict[str, str]:
    by_path = {s.vault_path: s.repo_id for s in summaries}
    out: dict[str, str] = {}
    for vault_path, body in read_business_notes("Frontend"):
        repo_id = by_path.get(vault_path)
        if repo_id:
            out[repo_id] = body
    return out


def _repo_card_filename(repo_id: str) -> str:
    return f"App-{repo_id.replace('/', '-')}.md"


_REPO_BLURBS: dict[str, str] = {
    "scrat/camila": (
        "Primary **filmnet.ir** consumer web — Next.js + React, video.js playback, "
        "browse/detail/subscribe flows against **scrat/scrat** APIs."
    ),
    "scrat/carla": (
        "**tv.filmnet.ir** lean TV web client — simplified MP4 playback and remote-friendly UX."
    ),
    "scrat/anil": "Mobile-oriented web shell / hybrid entry — confirm product owner for surface mapping.",
    "neptune/anouk": "Neptune mobile web / hybrid client — pairs with app store wrappers where used.",
    "filmnet-v2/filmnet-admin-panel": (
        "Internal **VOD admin** UI for catalog, packages, and ops workflows."
    ),
    "filmnet-v2/custom-landing": "Campaign and **marketing landing** pages for acquisition funnels.",
}


def _repo_card(
    repo_id: str,
    topic: str,
    summary: FrontendScanSummary | None,
    body: str,
) -> str:
    domain = summary.domain if summary else "Frontend app"
    slug = repo_id.replace("/", "-")
    lines = [
        f"# {repo_id}",
        "",
        f"**Domain:** {domain} · **Topic:** [[{topic}/README|{topic}]]",
        "",
        "## Filmnet role",
        "",
        _REPO_BLURBS.get(repo_id, f"Client surface supporting **{domain.lower()}**."),
        "",
        "## Tier-1 scan",
        "",
        f"- Full scan: {_scan_link(summary, repo_id)}",
        f"- Rescan: `./run.sh frontend-scan --force`",
        "",
    ]
    if summary:
        lines.extend(
            [
                f"- Branch: `{summary.branch}` · commit `{summary.commit}`",
                f"- Languages: {', '.join(summary.languages) or '—'}",
                "",
            ]
        )
        if summary.frameworks:
            lines.extend(["## Stack", "", *[f"- {f}" for f in summary.frameworks], ""])
        if summary.routes:
            lines.extend(["## Routes / pages (sample)", ""])
            for r in summary.routes[:10]:
                lines.append(f"- `{r}`")
            lines.append("")
    else:
        lines.extend(
            [
                "- _Clone/scan pending — run `./run.sh frontend-clone` + `frontend-scan`._",
                "",
            ]
        )
    lines.extend(
        [
            "## See also",
            "",
            "- [[Product-Model-Frontend]]",
            "- [[Client-Journey-Map]]",
            "- [[../Backend/architecture/Product-Model-Backend|Backend product model]]",
            "- [[Filmnet-System-Map]]",
            "",
        ]
    )
    return "\n".join(lines)


def _hub_readme(topics: list[dict[str, Any]], summaries: list[FrontendScanSummary]) -> str:
    scanned = len(summaries)
    total = len(frontend_repos_for_vault())
    topic_links: list[str] = []
    for topic in topics:
        tid = str(topic.get("id") or "")
        if tid in ("root",):
            continue
        title = str(topic.get("title") or tid)
        topic_links.append(f"- [[{tid}/README|{title}]]")

    return "\n".join(
        [
            "# Frontend documentation hub",
            "",
            "Curated **client-surface** guides for Filmnet web and admin repos. "
            "Tier-1 scans live under `References/Business/Frontend/`. "
            f"**{scanned}/{total}** repos scanned. Refresh: `./run.sh frontend-vault-docs`.",
            "",
            "## Topics",
            "",
            *topic_links,
            "",
            "## Related vault",
            "",
            "- [[../Backend/root/README|Backend hub]] — APIs, entitlement, CDN",
            "- [[../Mobile/New/README|Mobile (KMP)]] — iOS / multi-platform",
            "- [[../Mobile/Legacy/README|Mobile (Indra legacy)]]",
            "- [[../../References/Business/Frontend-Codebase-Index|Frontend codebase index]]",
            "- [[../../References/Business/Filmnet-System-Map|Filmnet system map]]",
            "",
            "## Commands",
            "",
            "- `./run.sh frontend-clone` — clone/pull frontend repos",
            "- `./run.sh frontend-scan` — tier-1 scan → `References/Business/Frontend/`",
            "- `./run.sh frontend-vault-docs` — regenerate this tree",
            "- `./run.sh codebase-sync` — full clone, scan, guides, graphify",
            "",
        ]
    )


def _product_model_frontend(by_repo: dict[str, FrontendScanSummary]) -> str:
    lines = [
        "# Frontend product model",
        "",
        "How Filmnet **client surfaces** map to backend domains. "
        "Confirm UX details with product — this is scan- and vault-derived.",
        "",
        "## Surfaces",
        "",
        "| Surface | Repo | Backend dependency | Mobile docs |",
        "| --- | --- | --- | --- |",
        "| **Camila** (filmnet.ir) | [[consumer-web/App-scrat-camila|scrat/camila]] | [[../Backend/catalog-api/Service-scrat-scrat|scrat/scrat]] · payment | [[../Mobile/New/README|KMP]] |",
        "| **Carla** (TV web) | [[tv-web/App-scrat-carla|scrat/carla]] | scrat + CDN MP4 | — |",
        "| **Admin** | [[admin/App-filmnet-v2-filmnet-admin-panel|filmnet-admin-panel]] | backoffice APIs | — |",
        "| **Landing** | [[marketing/App-filmnet-v2-custom-landing|custom-landing]] | marketing CMS | — |",
        "| **KMP / Indra** | — | scrat APIs | [[../Mobile/New/README|New]] · [[../Mobile/Legacy/README|Legacy]] |",
        "",
        "## Playback stack",
        "",
        "- **Camila** — video.js + HLS from CDN stack ([[../Backend/streaming-cdn/README|streaming-cdn]])",
        "- **Carla** — lean MP4 paths",
        "- **Indra / KMP** — ExoPlayer (see Mobile tree, not Frontend)",
        "",
        "## Scanned repos",
        "",
    ]
    for repo in frontend_repos_for_vault():
        s = by_repo.get(repo.id)
        lines.append(f"- `{repo.id}` — {_scan_link(s, repo.id)}")
    lines.extend(
        [
            "",
            "See also [[Client-Surface-Index]] · [[../Backend/architecture/Client-Surface-Map|Backend client map]].",
            "",
        ]
    )
    return "\n".join(lines)


def _client_journey_map(by_repo: dict[str, FrontendScanSummary]) -> str:
    return "\n".join(
        [
            "# Client journey map (frontend lens)",
            "",
            "User journeys as experienced on **web/admin** clients — backend detail in "
            "[[../Backend/architecture/Journey-Map|Backend journey map]].",
            "",
            "## Subscribe (Camila)",
            "",
            "Package picker → payment redirect → entitlement reflected in UI → "
            "playback enabled. APIs: [[../Backend/subscriptions/README|subscriptions]] · "
            "[[../Backend/catalog-api/Service-scrat-scrat|scrat]].",
            "",
            "## Browse & detail",
            "",
            "Home rails, search, genres, title detail — **Camila** routes from tier-1 scan. "
            f"Scan: {_scan_link(by_repo.get('scrat/camila'), 'scrat/camila')}.",
            "",
            "## Watch",
            "",
            "video.js player on Camila; Carla uses simplified MP4. CDN URLs from "
            "[[../Backend/streaming-cdn/CDN-And-Playback|CDN pipeline]].",
            "",
            "## Admin ops",
            "",
            f"VOD admin: {_scan_link(by_repo.get('filmnet-v2/filmnet-admin-panel'), 'filmnet-v2/filmnet-admin-panel')}.",
            "",
        ]
    )


def _client_surface_index(by_repo: dict[str, FrontendScanSummary]) -> str:
    lines = [
        "# Client surface index",
        "",
        "Quick index of frontend repos by product surface.",
        "",
        "| Surface | Repo | Scan |",
        "| --- | --- | --- |",
    ]
    for repo in frontend_repos_for_vault():
        s = by_repo.get(repo.id)
        lines.append(f"| {s.domain if s else repo.id} | `{repo.id}` | {_scan_link(s, repo.id)} |")
    lines.append("")
    return "\n".join(lines)


def _topic_readme(
    topic_id: str,
    title: str,
    repo_ids: list[str],
    by_repo: dict[str, FrontendScanSummary],
    *,
    purpose: str,
    journeys: list[str],
) -> str:
    return "\n".join(
        [
            f"# {title}",
            "",
            purpose,
            "",
            "## User journeys",
            "",
            *[f"- {j}" for j in journeys],
            "",
            "## Repositories",
            "",
            *_repo_table_rows(repo_ids, by_repo),
            "",
            "## Related",
            "",
            "- [[../root/README|Frontend hub]]",
            "- [[../architecture/Product-Model-Frontend]]",
            "- [[../Backend/root/README|Backend hub]]",
            "",
        ]
    )


_TOPIC_COPY: dict[str, dict[str, Any]] = {
    "consumer-web": {
        "purpose": (
            "**filmnet.ir** consumer experience — browse, detail, subscribe, and watch "
            "using Next.js + React against scrat APIs."
        ),
        "journeys": [
            "Home & discovery rails",
            "Content detail and packages",
            "Subscribe / rent checkout",
            "Playback (video.js + HLS)",
        ],
    },
    "tv-web": {
        "purpose": "**tv.filmnet.ir** TV-optimized web with simplified navigation and MP4 playback.",
        "journeys": ["Lean browse", "Remote-friendly detail", "MP4 watch"],
    },
    "admin": {
        "purpose": "Internal admin UI for catalog, packages, and VOD operations.",
        "journeys": ["Catalog CMS workflows", "Package configuration", "Ops dashboards"],
    },
    "marketing": {
        "purpose": "Campaign landing pages and acquisition funnels.",
        "journeys": ["Landing → signup", "Promo deep-links"],
    },
    "mobile-web": {
        "purpose": "Mobile web shells and hybrid entry points (not native KMP/Indra — see Mobile tree).",
        "journeys": ["Mobile web browse", "App store wrapper entry"],
    },
}


def publish_frontend_vault_docs() -> dict[str, Any]:
    topics = _load_topics_config()
    summaries = load_frontend_scan_summaries()
    by_repo = summary_by_repo(summaries)
    written: list[str] = []

    written.append(
        _write_frontend_doc(
            "root",
            "README.md",
            _hub_readme(topics, summaries),
            title="Frontend documentation hub",
        )
    )
    written.append(
        _write_frontend_doc(
            "architecture",
            "Product-Model-Frontend.md",
            _product_model_frontend(by_repo),
            title="Frontend product model",
        )
    )
    written.append(
        _write_frontend_doc(
            "architecture",
            "Client-Journey-Map.md",
            _client_journey_map(by_repo),
            title="Client journey map",
        )
    )
    written.append(
        _write_frontend_doc(
            "architecture",
            "Client-Surface-Index.md",
            _client_surface_index(by_repo),
            title="Client surface index",
        )
    )

    topic_map = _repo_topic_map(topics)
    bodies = _scan_bodies_by_repo(summaries)
    for repo in list_frontend_repos():
        if is_mobile_legacy_repo(repo.id):
            continue
        repo_id = repo.id
        topic = topic_map.get(repo_id, "mobile-web")
        summary = by_repo.get(repo_id)
        body = bodies.get(repo_id, "")
        written.append(
            _write_frontend_doc(
                topic,
                _repo_card_filename(repo_id),
                _repo_card(repo_id, topic, summary, body),
                title=repo_id,
                metadata={"frontend_repo_id": repo_id},
            )
        )

    for topic in topics:
        tid = str(topic.get("id") or "")
        if tid in ("root", "architecture"):
            continue
        meta = _TOPIC_COPY.get(tid, {})
        repo_ids = [str(r) for r in (topic.get("repos") or [])]
        written.append(
            _write_frontend_doc(
                tid,
                "README.md",
                _topic_readme(
                    tid,
                    str(topic.get("title") or tid),
                    repo_ids,
                    by_repo,
                    purpose=str(meta.get("purpose") or f"Frontend apps — {tid}."),
                    journeys=list(meta.get("journeys") or []),
                ),
                title=str(topic.get("title") or tid),
            )
        )

    hook = enqueue_graphify_after_write(vault_path=_FRONTEND_PREFIX, source="frontend_vault_docs")
    return {
        "ok": True,
        "written": len(written),
        "paths": written,
        "scans": len(summaries),
        "graphify": hook,
    }
