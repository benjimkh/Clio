"""Competitor public research — tier-1 fetch + vault clippings + gap docs."""

from __future__ import annotations

import html
import re
import ssl
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from src.config import CONFIG_DIR
from src.integrations.business_vault import BUSINESS_PREFIX, read_business_notes, write_business_note
from src.integrations.cache_store import append_audit, utc_now, write_cache

USER_AGENT = "Clio-BusinessIntel/1.0 (Filmnet internal research; public pages only)"
FETCH_CACHE = "competitor_fetch_state.json"
_MAX_BYTES = 500_000
_STRIP_TAGS = re.compile(r"<[^>]+>")


def load_competitor_config() -> dict[str, Any]:
    path = CONFIG_DIR / "competitors.yaml"
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def _fetch_url(url: str, *, timeout: float = 20.0) -> tuple[str, str | None]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            raw = resp.read(_MAX_BYTES)
            charset = resp.headers.get_content_charset() or "utf-8"
            text = raw.decode(charset, errors="replace")
            return text, None
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        return "", str(exc)[:300]


def _html_to_text(page: str) -> str:
    page = re.sub(r"(?is)<script.*?>.*?</script>", " ", page)
    page = re.sub(r"(?is)<style.*?>.*?</style>", " ", page)
    page = _STRIP_TAGS.sub(" ", page)
    page = html.unescape(page)
    page = re.sub(r"\s+", " ", page).strip()
    return page[:8000]


def fetch_competitor_pages(competitor: dict[str, Any]) -> dict[str, Any]:
    cid = str(competitor.get("id") or "")
    name = str(competitor.get("name") or cid)
    urls = competitor.get("urls") or []
    pages: list[dict[str, Any]] = []
    for url in urls:
        html_text, err = _fetch_url(str(url))
        append_audit("competitor_fetch", competitor=cid, url=url, ok=not err)
        pages.append(
            {
                "url": url,
                "error": err or "",
                "excerpt": _html_to_text(html_text) if html_text else "",
                "fetched_at": utc_now(),
            }
        )
    return {"id": cid, "name": name, "domain": competitor.get("domain"), "pages": pages}


def _clipping_markdown(comp: dict[str, Any], fetch_result: dict[str, Any]) -> str:
    lines = [
        f"# Competitor clipping: {comp.get('name')}",
        "",
        f"- Domain: `{comp.get('domain')}`",
        f"- Role: {comp.get('role', 'competitor')}",
        f"- Researched: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
        "",
    ]
    for page in fetch_result.get("pages") or []:
        lines.extend(
            [
                f"## {page.get('url')}",
                "",
            ]
        )
        if page.get("error"):
            lines.append(f"_Fetch error: {page.get('error')}_")
        else:
            lines.append(str(page.get("excerpt") or "_(empty)_"))
        lines.append("")
    lines.extend(
        [
            "## Notes",
            "",
            "_Public pages only — no authenticated app teardown._",
            "",
        ]
    )
    return "\n".join(lines)


def discover_additional_competitors() -> list[dict[str, str]]:
    """Return extra competitor hints from search queries (names/domains only)."""
    cfg = load_competitor_config()
    queries = cfg.get("search_queries") or []
    discovered: list[dict[str, str]] = []
    known_domains = {
        str(c.get("domain") or "").lower()
        for c in (cfg.get("seed_competitors") or [])
    }
    domain_re = re.compile(r"https?://(?:www\.)?([a-z0-9.-]+\.(?:ir|com))", re.I)
    for query in queries[:3]:
        try:
            from urllib.parse import quote_plus

            search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(str(query))}"
            html_text, err = _fetch_url(search_url, timeout=15.0)
            if err or not html_text:
                continue
            for match in domain_re.finditer(html_text):
                domain = match.group(1).lower()
                if domain in known_domains:
                    continue
                if any(x in domain for x in ("google", "duckduckgo", "wikipedia", "youtube")):
                    continue
                discovered.append({"domain": domain, "source_query": str(query)})
                known_domains.add(domain)
        except Exception:
            continue
    return discovered[:8]


def run_competitor_fetch(*, refresh_graphify: bool = False) -> dict[str, Any]:
    cfg = load_competitor_config()
    seeds = cfg.get("seed_competitors") or []
    written: list[dict[str, Any]] = []
    for comp in seeds:
        if not isinstance(comp, dict):
            continue
        result = fetch_competitor_pages(comp)
        cid = str(comp.get("id") or "unknown")
        md = _clipping_markdown(comp, result)
        row = write_business_note(
            f"Competitors/{cid}.md",
            md,
            title=f"Competitor: {comp.get('name')}",
            topic="competitors",
            tags=["competitors", cid],
            refresh_graphify=False,
        )
        written.append(row)

    extra = discover_additional_competitors()
    if extra:
        body = "\n".join(
            ["# Discovered competitors (search)", ""]
            + [f"- `{d['domain']}` (query: {d.get('source_query')})" for d in extra]
            + ["", "_Verify manually before treating as direct VOD competitors._", ""]
        )
        write_business_note(
            "Competitors/_discovered.md",
            body,
            title="Discovered competitors",
            topic="competitors",
            tags=["competitors", "discovered"],
            refresh_graphify=False,
        )

    write_cache(FETCH_CACHE, {"updated_at": utc_now(), "competitors": len(written), "discovered": extra})

    out: dict[str, Any] = {"clippings": written, "discovered": extra}
    if refresh_graphify:
        from src.integrations.graphify_jobs import enqueue_graphify_after_write

        out["graphify"] = enqueue_graphify_after_write(vault_path=BUSINESS_PREFIX, source="competitor_fetch")
    return out


def _synthesize_gap_docs(*, refresh_graphify: bool = True, prefer_claude: bool | None = None) -> dict[str, Any]:
    from src.integrations.competitor_intel import synthesize_vault_docs

    synth = synthesize_vault_docs(prefer_claude=prefer_claude)
    gap_md = str(synth.get("gap_md") or "")
    rec_md = str(synth.get("rec_md") or "")
    if not gap_md.strip():
        raise RuntimeError("Gap synthesis produced empty output")

    gap_row = write_business_note(
        "Competitor-Gap-Analysis.md",
        gap_md,
        title="Competitor Gap Analysis",
        topic="competitors",
        tags=["competitors", "gap-analysis"],
        refresh_graphify=False,
    )
    rec_row = write_business_note(
        "Competitor-Recommendations.md",
        rec_md,
        title="Competitor Recommendations",
        topic="competitors",
        tags=["competitors", "recommendations"],
        refresh_graphify=False,
    )
    out = {
        "gap": gap_row,
        "recommendations": rec_row,
        "source": synth.get("source"),
        "intel_index": synth.get("index"),
    }
    if refresh_graphify:
        from src.integrations.graphify_jobs import enqueue_graphify_after_write

        out["graphify"] = enqueue_graphify_after_write(vault_path=BUSINESS_PREFIX, source="competitor_synth")
    return out


def run_competitor_scan(
    *,
    fetch: bool = True,
    synthesize: bool = True,
    refresh_graphify: bool = True,
    prefer_claude: bool | None = None,
) -> dict[str, Any]:
    result: dict[str, Any] = {}
    if fetch:
        result["fetch"] = run_competitor_fetch(refresh_graphify=False)
    if synthesize:
        result["synthesis"] = _synthesize_gap_docs(refresh_graphify=refresh_graphify, prefer_claude=prefer_claude)
    elif refresh_graphify:
        from src.integrations.graphify_jobs import enqueue_graphify_after_write

        result["graphify"] = enqueue_graphify_after_write(vault_path=BUSINESS_PREFIX, source="competitor_scan")
    return result
