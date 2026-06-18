"""Build Filmnet business map docs from tier-1 backend scans (optional local LLM polish)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from src.config import get_settings
from src.integrations.backend_repos import BackendRepo, list_backend_repos
from src.integrations.business_scan_aggregate import (
    build_deterministic_overview,
    build_deterministic_system_map,
    load_scan_summaries,
    scans_only_context,
)
from src.integrations.business_vault import BUSINESS_PREFIX, read_business_notes, write_business_note
from src.integrations.prompt_loader import load_prompt


class BusinessMapError(RuntimeError):
    pass


_REPO_ID_FM = re.compile(r"^backend_repo_id:\s*(.+)$", re.MULTILINE)


def _repo_id_from_scan_note(text: str, slug: str) -> str:
    match = _REPO_ID_FM.search(text)
    if match:
        return match.group(1).strip()
    return slug.replace("-", "/")


def _tier1_system_map_table() -> str:
    """Deterministic repo inventory table — no LLM."""
    rows = ["| Repo | Group | Vault scan |", "| --- | --- | --- |"]
    for note_path, text in read_business_notes("Codebase"):
        slug = Path(note_path).stem
        repo_id = _repo_id_from_scan_note(text, slug)
        group = repo_id.split("/", 1)[0] if "/" in repo_id else "?"
        rows.append(f"| `{repo_id}` | {group} | `{note_path}` |")
    if len(rows) == 2:
        for repo in list_backend_repos():
            rows.append(f"| `{repo.id}` | {repo.group} | _(not scanned)_ |")
    return "\n".join(rows)


def append_scan_capabilities(repo: BackendRepo, scan_data: dict[str, Any], vault_path: str) -> None:
    """Optional LLM: append business capability bullets to scan note."""
    from src.integrations.query_synthesize import resolve_synthesize_backend

    backend = resolve_synthesize_backend()
    prompt = (
        f"Repo: {repo.id}\n\nScan JSON:\n{json.dumps(scan_data, indent=2, ensure_ascii=False)[:12000]}"
    )
    system = load_prompt("backend-scan-synthesize.md")
    bullets = _run_synth(prompt, system, backend=backend, route="backend_scan_synth")
    from src.config import vault_root_path

    path = vault_root_path() / vault_path
    if not path.is_file():
        return
    text = path.read_text(encoding="utf-8")
    marker = "## Business capabilities"
    if marker not in text:
        return
    head, _, _tail = text.partition(marker)
    new_body = head + marker + "\n\n" + bullets.strip() + "\n"
    path.write_text(new_body, encoding="utf-8")


def _run_synth(
    prompt: str,
    system: str,
    *,
    backend: str,
    route: str,
    max_tokens: int = 900,
    max_prompt_chars: int = 16_000,
    timeout: float = 120.0,
) -> str:
    from src.config import get_settings
    from src.integrations.lmstudio import LMStudioError, run_lmstudio

    settings = get_settings()
    if backend in {"auto", "lmstudio"}:
        try:
            result = run_lmstudio(
                prompt,
                system=system,
                model=settings.lmstudio_model_9b,
                max_tokens=max_tokens,
                temperature=0.2,
                max_prompt_chars=max_prompt_chars,
                timeout=timeout,
                usage_agent="business",
                usage_route=route,
            )
            return result.text.strip()
        except LMStudioError:
            if backend == "lmstudio":
                raise BusinessMapError("LM Studio unavailable") from None

    if backend in {"auto", "hermes"}:
        from src.integrations.hermes_chat import HermesChatError, run_hermes_chat

        message = f"{system}\n\n---\n\n{prompt}"
        try:
            result = run_hermes_chat(
                message,
                timeout=180,
                source=route,
                usage_agent="business",
                usage_route=route,
            )
            return result.reply.strip()
        except HermesChatError as exc:
            raise BusinessMapError(str(exc)) from exc

    raise BusinessMapError("No synthesize backend available")


def build_business_documents(*, use_llm: bool | None = None, refresh_graphify: bool = True) -> dict[str, Any]:
    settings = get_settings()
    if use_llm is None:
        use_llm = settings.clio_business_map_llm

    summaries = load_scan_summaries()
    table = _tier1_system_map_table()
    scan_map = build_deterministic_system_map(summaries) if summaries else ""
    scan_overview = build_deterministic_overview(summaries) if summaries else ""
    repo_list = ", ".join(f"`{r.id}`" for r in list_backend_repos())
    scanned = len(summaries)

    tier1_map = "\n".join(
        [
            "# Filmnet System Map",
            "",
            f"Backend inventory ({scanned or 17} repos) — tier-1 from `./run.sh backend-scan` only.",
            "See [[Filmnet-Business-Overview]] · [[Deprecated-Services-Map]].",
            "",
            "## Backend repositories",
            "",
            table,
            "",
        ]
    )
    if scan_map:
        tier1_map += scan_map + "\n"
    else:
        tier1_map += "_No codebase scans in vault — run `./run.sh backend-scan` first._\n"

    if use_llm and summaries:
        from src.integrations.query_synthesize import resolve_synthesize_backend

        backend = resolve_synthesize_backend()
        system = load_prompt("business-map-scans-only.md")
        context = scans_only_context(summaries)
        prompt = (
            f"Backend repos: {repo_list}\n\n"
            f"Deterministic map already written:\n{scan_map[:6000]}\n\n"
            f"Scan summaries:\n{context}\n\n"
            "Add a concise supplement — do not repeat the inventory table."
        )
        llm_section = _run_synth(prompt, system, backend=backend, route="business_map_synth")
        tier1_map += "\n## Local model supplement (scans only)\n\n" + llm_section + "\n"

    overview_parts = [
        "# Filmnet Business Overview",
        "",
        "Revenue, entitlement, and streaming domains — inferred from backend scan notes only.",
        "",
        "## Backend scope",
        "",
        f"Seventeen scratnet backend repos under `Develop/backend/` (branch per `config/backend_repos.yaml`).",
        "",
        table,
        "",
    ]
    if scan_overview:
        overview_parts.append(scan_overview)
        overview_parts.append("")
    elif not summaries:
        overview_parts.append("_Run `./run.sh backend-scan` then `./run.sh business-map`._\n")

    if use_llm and summaries:
        from src.integrations.query_synthesize import resolve_synthesize_backend

        backend = resolve_synthesize_backend()
        system = load_prompt("business-map-scans-only.md")
        prompt = (
            "Focus on **Revenue and entitlement flows** and **Critical dependencies** only.\n\n"
            f"Scans:\n{scans_only_context(summaries, max_chars=8000)}"
        )
        overview_llm = _run_synth(prompt, system, backend=backend, route="business_overview_synth")
        overview_parts.extend(["## Local model supplement (scans only)", "", overview_llm, ""])

    readme = "\n".join(
        [
            "# Business intelligence",
            "",
            "Clio-generated business corpus for consult, competitor analysis, and feature baking.",
            "",
            "## Index",
            "",
            "- [[Intake-Knowledge-Index]] — task intake retrieval map (teams, SSO, partners)",
            "- [[Partner-SSO-Integrations]]",
            "- [[Partner-Products-Index]]",
            "- [[Filmnet-System-Map]]",
            "- [[Filmnet-Business-Overview]]",
            "- [[Deprecated-Services-Map]]",
            "- [[Competitor-Gap-Analysis]]",
            "- [[Competitor-Recommendations]]",
            "- [[Learnings/Competitor-Intel-Index]] — structured competitor facts (local-model path)",
            "- [[Learnings/Filmnet-Site-Intel-Index]] — filmnet.ir UX/business crawl (Consult baseline)",
            "- [[Filmnet-System-Map]] — links all 17 repo scans",
            "- Codebase scans (17 repos): `References/Business/Codebase/` — `./run.sh backend-scan`",
            "- Competitor clippings: `References/Business/Competitors/`",
            "- Feature PRDs: `References/Business/Features/`",
            "",
            "## Model tiers",
            "",
            "| Tier | When | Command / flag |",
            "| --- | --- | --- |",
            "| 0 — deterministic | Always | `./run.sh backend-scan` · `./run.sh business-map --no-llm` |",
            "| 1 — local LLM | Optional polish | `./run.sh business-map` (set `CLIO_BUSINESS_MAP_LLM=true`) |",
            "| 2 — Claude | One-time vault rebuild | `./run.sh competitor-scan` · `./run.sh filmnet-site-scan` · feature bake flags |",
            "",
            "After tier-2 runs, consult/Ops use **Learnings/** + JSON caches — no Claude required per request.",
            "",
            "## Commands",
            "",
            "- `./run.sh backend-clone` — clone/pull 17 repos",
            "- `./run.sh backend-scan` — tier-1 codebase scan",
            "- `./run.sh business-map` — regenerate map docs (scans only by default)",
            "- `./run.sh competitor-scan` — fetch + Claude vault rebuild + intel cache",
            "- `./run.sh filmnet-site-scan` — crawl filmnet.ir once → UX/business baseline",
            "- `./run.sh feature-bake \"idea\"` or chat `feature: ...`",
            "",
        ]
    )

    results = []
    for rel, body, title in [
        ("README.md", readme, "Business intelligence"),
        ("Filmnet-System-Map.md", tier1_map, "Filmnet System Map"),
        ("Filmnet-Business-Overview.md", "\n".join(overview_parts), "Filmnet Business Overview"),
    ]:
        row = write_business_note(
            rel,
            body,
            title=title,
            topic="business",
            tags=["business", "map"],
            refresh_graphify=False,
        )
        results.append(row)

    out: dict[str, Any] = {
        "documents": results,
        "scans_used": scanned,
        "use_llm": use_llm,
        "source": "scans_only",
    }
    if refresh_graphify:
        from src.integrations.graphify_jobs import enqueue_graphify_after_write

        out["graphify"] = enqueue_graphify_after_write(vault_path=BUSINESS_PREFIX, source="business_map")
    return out
