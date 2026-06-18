"""filmnet.ir tier-1 crawl + Claude baseline — Consult reads cache on every request."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

from src.config import CONFIG_DIR, get_settings
from src.integrations.business_vault import BUSINESS_PREFIX, read_business_notes, write_business_note
from src.integrations.cache_store import append_audit, read_cache, utc_now, write_cache
from src.integrations.claude_code import ClaudeCodeError, run_claude
from src.integrations.competitor_research import _fetch_url, _html_to_text
from src.integrations.prompt_loader import load_prompt

INTEL_CACHE = "filmnet_site_intel.json"
FETCH_CACHE = "filmnet_site_fetch_state.json"
UX_DOC = "Learnings/Filmnet-Site-UX.md"
BUSINESS_DOC = "Learnings/Filmnet-Site-Business.md"
INDEX_DOC = "Learnings/Filmnet-Site-Intel-Index.md"
CLIPPINGS_PREFIX = "Filmnet-Site"

_UX = re.compile(r"---UX---\s*(.*?)\s*---BUSINESS---", re.S)
_BUSINESS = re.compile(r"---BUSINESS---\s*(.*?)\s*---INTEL_JSON---", re.S)
_INTEL_JSON = re.compile(r"---INTEL_JSON---\s*(.*?)\s*\Z", re.S)


def load_filmnet_site_config() -> dict[str, Any]:
    path = CONFIG_DIR / "filmnet_site.yaml"
    if not path.is_file():
        return {"seed_urls": [{"url": "https://filmnet.ir/", "label": "home"}]}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def load_site_intel() -> dict[str, Any]:
    data = read_cache(INTEL_CACHE)
    return data if isinstance(data, dict) else {}


def save_site_intel(payload: dict[str, Any]) -> None:
    payload.setdefault("updated_at", datetime.now(timezone.utc).replace(microsecond=0).isoformat())
    write_cache(INTEL_CACHE, payload)
    append_audit("filmnet_site_intel_saved", source=payload.get("source", "unknown"))


def has_site_intel() -> bool:
    intel = load_site_intel()
    if intel.get("ux_patterns") or intel.get("surfaces"):
        return True
    from src.config import vault_root_path

    return (vault_root_path() / BUSINESS_PREFIX / UX_DOC).is_file()


def _url_slug(url: str) -> str:
    path = urlparse(url).path.strip("/") or "home"
    return re.sub(r"[^a-z0-9-]+", "-", path.lower()).strip("-") or "home"


def fetch_site_pages() -> list[dict[str, Any]]:
    cfg = load_filmnet_site_config()
    pages: list[dict[str, Any]] = []
    for row in cfg.get("seed_urls") or []:
        if not isinstance(row, dict):
            continue
        url = str(row.get("url") or "").strip()
        if not url:
            continue
        label = str(row.get("label") or _url_slug(url))
        html_text, err = _fetch_url(url)
        append_audit("filmnet_site_fetch", url=url, label=label, ok=not err)
        pages.append(
            {
                "url": url,
                "label": label,
                "error": err or "",
                "excerpt": _html_to_text(html_text) if html_text else "",
                "fetched_at": utc_now(),
            }
        )
    write_cache(FETCH_CACHE, {"updated_at": utc_now(), "pages": len(pages)})
    return pages


def _clipping_markdown(pages: list[dict[str, Any]]) -> str:
    lines = [
        "# Filmnet.ir crawl clippings",
        "",
        f"- Crawled: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
        "- Public pages only — tier-1 HTML fetch",
        "",
    ]
    for page in pages:
        lines.extend([f"## {page.get('label')} — {page.get('url')}", ""])
        if page.get("error"):
            lines.append(f"_Fetch error: {page.get('error')}_")
        else:
            lines.append(str(page.get("excerpt") or "_(empty)_"))
        lines.append("")
    return "\n".join(lines)


def write_site_clippings(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    written: list[dict[str, Any]] = []
    for page in pages:
        label = str(page.get("label") or "page")
        slug = _url_slug(str(page.get("url") or label))
        body = "\n".join(
            [
                f"# Filmnet.ir: {label}",
                "",
                f"- URL: `{page.get('url')}`",
                f"- Fetched: {page.get('fetched_at', utc_now())}",
                "",
                str(page.get("excerpt") or "_(empty)_")
                if not page.get("error")
                else f"_Fetch error: {page.get('error')}_",
                "",
            ]
        )
        row = write_business_note(
            f"{CLIPPINGS_PREFIX}/{slug}.md",
            body,
            title=f"Filmnet.ir: {label}",
            topic="filmnet-site",
            tags=["filmnet", "site-crawl", label],
            refresh_graphify=False,
        )
        written.append(row)
    return written


def parse_crawl_output(raw: str) -> tuple[str, str, dict[str, Any]]:
    ux_m = _UX.search(raw)
    biz_m = _BUSINESS.search(raw)
    json_m = _INTEL_JSON.search(raw)
    ux_md = ux_m.group(1).strip() if ux_m else raw.strip()
    biz_md = biz_m.group(1).strip() if biz_m else ""
    intel: dict[str, Any] = {}
    if json_m:
        try:
            intel = json.loads(json_m.group(1).strip())
        except json.JSONDecodeError:
            intel = {"parse_error": True}
    return ux_md, biz_md, intel


def build_index_md(intel: dict[str, Any], *, ux_path: str, business_path: str) -> str:
    ux_lines = [f"- {p}" for p in (intel.get("ux_patterns") or [])] or ["- _(none)_"]
    biz_lines = [f"- {m}" for m in (intel.get("monetization") or [])] or ["- _(none)_"]
    unk_lines = [f"- {u}" for u in (intel.get("unknown") or [])] or ["- _(none)_"]
    return "\n".join(
        [
            "# Filmnet Site Intel Index",
            "",
            "One-time `./run.sh filmnet-site-scan` → Consult uses this on **every** feature/consult request.",
            "",
            f"- Updated: {intel.get('updated_at', '—')}",
            f"- Source: `{intel.get('source', '—')}`",
            f"- UX doc: `{BUSINESS_PREFIX}/{ux_path}`",
            f"- Business doc: `{BUSINESS_PREFIX}/{business_path}`",
            f"- Cache: `data/cache/{INTEL_CACHE}`",
            "",
            "## UX patterns (structured)",
            "",
            *ux_lines,
            "",
            "## Monetization (structured)",
            "",
            *biz_lines,
            "",
            "## Unknown / needs login or app",
            "",
            *unk_lines,
            "",
            "## Refresh",
            "",
            "- Re-run `./run.sh filmnet-site-scan` after major filmnet.ir redesign or quarterly.",
            "- Set `CLIO_FILMNET_SITE_CLAUDE=false` to re-fetch only (uses existing vault docs).",
            "",
        ]
    )


def rebuild_with_claude(pages: list[dict[str, Any]]) -> dict[str, Any]:
    settings = get_settings()
    system = load_prompt("filmnet-site-crawl-system.md")
    fetch_block = "\n\n".join(
        f"### {p.get('label')} — {p.get('url')}\n{(p.get('excerpt') or '')[:3500]}"
        if not p.get("error")
        else f"### {p.get('url')}\n_Fetch error: {p.get('error')}_"
        for p in pages
    )
    cfg_notes = str(load_filmnet_site_config().get("notes") or "").strip()
    prompt = (
        "Document public filmnet.ir UX and business model from tier-1 fetches.\n\n"
        f"{cfg_notes}\n\n"
        f"## Fetched pages\n{fetch_block or '_(no pages)_'}"
    )
    raw = run_claude(
        prompt,
        system_append=system,
        max_budget_usd=settings.clio_filmnet_site_budget_usd,
        timeout=settings.clio_filmnet_site_timeout_sec,
        usage_agent="business",
        usage_route="filmnet_site_claude",
    )
    ux_md, biz_md, intel_body = parse_crawl_output(raw)
    if not biz_md:
        biz_md = "_Regenerate — missing ---BUSINESS--- block._\n"
    intel_payload: dict[str, Any] = {
        "source": "claude",
        "verified_at": intel_body.get("verified_at") or datetime.now(timezone.utc).date().isoformat(),
        "surfaces": intel_body.get("surfaces") or [],
        "monetization": intel_body.get("monetization") or [],
        "ux_patterns": intel_body.get("ux_patterns") or [],
        "unknown": intel_body.get("unknown") or [],
        "source_urls": intel_body.get("source_urls") or [p.get("url") for p in pages],
    }
    save_site_intel(intel_payload)
    return {"ux_md": ux_md, "business_md": biz_md, "intel": intel_payload, "source": "claude"}


def rebuild_from_vault(*, pages: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    intel = load_site_intel()
    if intel.get("ux_patterns"):
        ux_md = ""
        biz_md = ""
        for vault_path, body in read_business_notes("Learnings"):
            text = body.split("---", 3)[-1].strip() if body.startswith("---") else body
            if vault_path.endswith("Filmnet-Site-UX.md"):
                ux_md = text
            elif vault_path.endswith("Filmnet-Site-Business.md"):
                biz_md = text
        if ux_md:
            return {"ux_md": ux_md, "business_md": biz_md, "intel": intel, "source": "cache"}
    clippings = _clipping_markdown(pages or [])
    ux_md = "\n".join(
        [
            "## Summary",
            "",
            "_Tier-1 fetch only — run `./run.sh filmnet-site-scan` with Claude once for full UX doc._",
            "",
            clippings[:6000],
        ]
    )
    biz_md = (
        "## Business model (inferred)\n\n"
        "_Incomplete without Claude synthesis — run `./run.sh filmnet-site-scan`._\n"
    )
    return {"ux_md": ux_md, "business_md": biz_md, "intel": {}, "source": "fetch_only"}


def synthesize_site_docs(*, pages: list[dict[str, Any]], prefer_claude: bool | None = None) -> dict[str, Any]:
    settings = get_settings()
    use_claude = settings.clio_filmnet_site_claude if prefer_claude is None else prefer_claude
    if use_claude:
        try:
            return rebuild_with_claude(pages)
        except ClaudeCodeError:
            pass
    return rebuild_from_vault(pages=pages)


def write_site_vault_docs(synth: dict[str, Any]) -> dict[str, Any]:
    intel = dict(synth.get("intel") or {})
    intel["updated_at"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    intel["source"] = synth.get("source", intel.get("source", "unknown"))
    if intel.get("ux_patterns") or synth.get("source") == "claude":
        save_site_intel(intel)

    ux_row = write_business_note(
        UX_DOC,
        str(synth.get("ux_md") or ""),
        title="Filmnet.ir UX baseline (crawl)",
        topic="filmnet-site",
        tags=["filmnet", "ux", "site-crawl"],
        refresh_graphify=False,
    )
    biz_row = write_business_note(
        BUSINESS_DOC,
        str(synth.get("business_md") or ""),
        title="Filmnet.ir business baseline (crawl)",
        topic="filmnet-site",
        tags=["filmnet", "business", "site-crawl"],
        refresh_graphify=False,
    )
    index_row = write_business_note(
        INDEX_DOC,
        build_index_md(intel, ux_path=UX_DOC, business_path=BUSINESS_DOC),
        title="Filmnet Site Intel Index",
        topic="filmnet-site",
        tags=["filmnet", "intel", "site-crawl"],
        refresh_graphify=False,
    )
    return {"ux": ux_row, "business": biz_row, "index": index_row, "intel": intel}


def site_context_snippet(*, max_chars: int = 5000) -> str:
    """Combined UX + business for Consult — 0 LLM, reads cache + vault."""
    parts: list[str] = []
    intel = load_site_intel()
    if intel:
        header = f"_Site intel: {intel.get('updated_at', '?')} · {intel.get('source', '?')}_"
        structured: list[str] = [header]
        for pattern in (intel.get("ux_patterns") or [])[:10]:
            structured.append(f"- UX: {pattern}")
        for item in (intel.get("monetization") or [])[:8]:
            structured.append(f"- Biz: {item}")
        for surf in (intel.get("surfaces") or [])[:6]:
            if isinstance(surf, dict):
                caps = ", ".join(str(c) for c in (surf.get("capabilities") or [])[:5])
                structured.append(f"- **{surf.get('id', '?')}** ({surf.get('url', '')}): {caps}")
        parts.append("\n".join(structured))

    used = sum(len(p) for p in parts)
    for rel in (UX_DOC, BUSINESS_DOC):
        for vault_path, body in read_business_notes("Learnings"):
            if not vault_path.endswith(Path(rel).name):
                continue
            text = body
            if text.startswith("---"):
                end = text.find("\n---", 3)
                if end != -1:
                    text = text[end + 4 :].lstrip()
            block = f"### `{BUSINESS_PREFIX}/{vault_path}`\n{text[:max(1200, max_chars // 2)]}\n"
            if used + len(block) > max_chars:
                break
            parts.append(block)
            used += len(block)
    return "\n\n".join(parts)[:max_chars]


def run_filmnet_site_scan(
    *,
    fetch: bool = True,
    synthesize: bool = True,
    prefer_claude: bool | None = None,
    refresh_graphify: bool = True,
) -> dict[str, Any]:
    result: dict[str, Any] = {}
    pages: list[dict[str, Any]] = []
    if fetch:
        pages = fetch_site_pages()
        result["fetch"] = {"pages": len(pages), "clippings": write_site_clippings(pages)}
    else:
        cfg = load_filmnet_site_config()
        pages = [
            {"url": r.get("url"), "label": r.get("label"), "excerpt": "", "error": "skipped"}
            for r in (cfg.get("seed_urls") or [])
            if isinstance(r, dict)
        ]

    if synthesize:
        synth = synthesize_site_docs(pages=pages, prefer_claude=prefer_claude)
        written = write_site_vault_docs(synth)
        written["source"] = synth.get("source")
        result["synthesis"] = written

    if refresh_graphify:
        from src.integrations.graphify_jobs import enqueue_graphify_after_write

        result["graphify"] = enqueue_graphify_after_write(
            vault_path=BUSINESS_PREFIX,
            source="filmnet_site_scan",
        )
    return result
