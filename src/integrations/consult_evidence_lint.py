"""Post-synth evidence lint for Consult / feature bake PRDs (tier-1, 0 LLM)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from src.integrations.backend_repos import list_backend_repos
from src.integrations.markdown_sections import extract_markdown_section

_REPO_BACKTICK = re.compile(r"`([\w][\w.-]*/[\w][\w.-]*)`")
_COMPETITIVE_HEADINGS = ("Competitive context", "Competitor context", "Competitive analysis")
_UX_HEADINGS = ("Current Filmnet UX (today)", "Current Filmnet UX", "Current UX (today)")

_UX_EVIDENCE_MARKERS = (
    "filmnet-site",
    "product-surfaces",
    "client-applications",
    "filmnet-site-ux",
    "filmnet-site-business",
)
_COMPETITOR_EVIDENCE_MARKERS = (
    "competitor-gap-analysis",
    "competitor-recommendations",
    "/competitors/",
    "references/business/competitors",
)


@dataclass
class EvidenceLintResult:
    warnings: list[str] = field(default_factory=list)
    unverified_repos: list[str] = field(default_factory=list)
    ux_needs_discovery: bool = False
    competitive_unverified: bool = False
    patched_body: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "warnings": list(self.warnings),
            "unverified_repos": list(self.unverified_repos),
            "ux_needs_discovery": self.ux_needs_discovery,
            "competitive_unverified": self.competitive_unverified,
        }


def _corpus_text(*, query_result: dict[str, Any] | None, retrieval_context: str) -> str:
    parts: list[str] = [retrieval_context or ""]
    for doc in (query_result or {}).get("documents") or []:
        parts.append(str(doc.get("vault_path") or ""))
        parts.append(str(doc.get("source_file") or ""))
        for sec in doc.get("sections") or []:
            parts.append(str(sec.get("label") or ""))
    return "\n".join(parts).lower()


def _has_marker(corpus: str, markers: tuple[str, ...]) -> bool:
    return any(m in corpus for m in markers)


def _backend_repo_ids() -> set[str]:
    return {repo.id.lower() for repo in list_backend_repos()}


def _extract_section_repo_claims(body: str, section_heading: str) -> list[str]:
    section = extract_markdown_section(body, section_heading) or ""
    if not section:
        return []
    return list(dict.fromkeys(_REPO_BACKTICK.findall(section)))


def _all_repo_claims(body: str) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for rid in _REPO_BACKTICK.findall(body):
        key = rid.lower()
        if key not in seen:
            seen.add(key)
            ordered.append(rid)
    return ordered


def _verify_repo(rid: str, *, corpus: str, backend_ids: set[str]) -> bool:
    low = rid.lower()
    if low in backend_ids:
        return True
    if low in corpus:
        return True
    slug = low.replace("/", "-")
    if slug in corpus:
        return True
    return False


def _patch_repo_lines(body: str, unverified: list[str]) -> str:
    if not unverified:
        return body
    lines: list[str] = []
    for line in body.splitlines():
        patched = line
        for rid in unverified:
            if f"`{rid}`" in line and "_(unverified)_" not in line:
                patched = f"{line.rstrip()} _(unverified)_"
                break
        lines.append(patched)
    return "\n".join(lines)


def _insert_after_heading(body: str, headings: tuple[str, ...], insert: str) -> str:
    if insert.strip() in body:
        return body
    for heading in headings:
        for level in ("##", "###"):
            pattern = rf"^({level}\s+{re.escape(heading)})\s*$"
            m = re.search(pattern, body, re.M)
            if m:
                pos = m.end()
                return body[:pos] + "\n\n" + insert + body[pos:]
    return body


def _patch_ux_section(body: str, *, needs_discovery: bool) -> str:
    if not needs_discovery:
        return body
    note = (
        "> **UX evidence:** _Needs discovery — verify against "
        "`References/Business/Learnings/Filmnet-Site-*` or "
        "`References/Filmnet-KB/product-KB/product-surfaces.md`._"
    )
    return _insert_after_heading(body, _UX_HEADINGS, note)


def _patch_competitive_section(body: str, *, unverified: bool) -> str:
    if not unverified:
        return body
    flag = (
        "_(unverified — cite `References/Business/Competitor-Gap-Analysis.md` "
        "or `Competitors/` clippings)_"
    )
    return _insert_after_heading(body, _COMPETITIVE_HEADINGS, flag)


def lint_consult_evidence(
    baked: str,
    *,
    query_result: dict[str, Any] | None = None,
    retrieval_context: str = "",
) -> EvidenceLintResult:
    """Validate PRD claims against retrieval corpus and backend repo registry."""
    body = (baked or "").strip()
    if not body:
        return EvidenceLintResult()

    corpus = _corpus_text(query_result=query_result, retrieval_context=retrieval_context)
    backend_ids = _backend_repo_ids()
    warnings: list[str] = []
    unverified: list[str] = []

    scope_repos = _extract_section_repo_claims(body, "Affected surfaces")
    if not scope_repos:
        scope_repos = [
            r
            for r in _all_repo_claims(body)
            if any(
                h in body.lower()
                for h in ("backend repo", "affected repo", "affected surfaces")
            )
        ]

    for rid in scope_repos:
        if not _verify_repo(rid, corpus=corpus, backend_ids=backend_ids):
            unverified.append(rid)
            warnings.append(
                f"Repo `{rid}` not in backend registry (17 repos) or retrieval context — flagged unverified."
            )

    ux_present = any(extract_markdown_section(body, h) for h in _UX_HEADINGS)
    ux_ok = _has_marker(corpus, _UX_EVIDENCE_MARKERS)
    ux_needs_discovery = bool(ux_present and not ux_ok)
    if ux_needs_discovery:
        warnings.append(
            "Current Filmnet UX section lacks Filmnet-Site or product-surfaces evidence in retrieval."
        )

    comp_present = any(extract_markdown_section(body, h) for h in _COMPETITIVE_HEADINGS)
    comp_ok = _has_marker(corpus, _COMPETITOR_EVIDENCE_MARKERS) or any(
        "competitor" in line.lower() and "`references/" in line.lower()
        for line in body.splitlines()
    )
    competitive_unverified = bool(comp_present and not comp_ok)
    if competitive_unverified:
        warnings.append(
            "Competitive context lacks Competitor-Gap-Analysis or Competitors/ vault citation."
        )

    patched = body
    patched = _patch_repo_lines(patched, unverified)
    patched = _patch_ux_section(patched, needs_discovery=ux_needs_discovery)
    patched = _patch_competitive_section(patched, unverified=competitive_unverified)

    return EvidenceLintResult(
        warnings=warnings,
        unverified_repos=unverified,
        ux_needs_discovery=ux_needs_discovery,
        competitive_unverified=competitive_unverified,
        patched_body=patched,
    )


def format_evidence_lint_footer(result: EvidenceLintResult) -> str:
    if not result.warnings:
        return ""
    lines = ["## Evidence lint", ""]
    for w in result.warnings:
        lines.append(f"- {w}")
    lines.append("")
    lines.append("_Tier-1 validator — strengthen citations or run `./run.sh competitor-scan` / `./run.sh filmnet-site-scan`._")
    return "\n".join(lines)


def apply_evidence_lint(
    baked: str,
    *,
    query_result: dict[str, Any] | None = None,
    retrieval_context: str = "",
    append_footer: bool = True,
) -> tuple[str, EvidenceLintResult]:
    """Patch weak sections and optionally append evidence lint footer."""
    result = lint_consult_evidence(
        baked,
        query_result=query_result,
        retrieval_context=retrieval_context,
    )
    out = result.patched_body or baked
    if append_footer and result.warnings:
        footer = format_evidence_lint_footer(result)
        if footer and footer not in out:
            out = f"{out.rstrip()}\n\n{footer}"
    return out, result
