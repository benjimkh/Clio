"""Detect deprecated services/logic across backend repos and relate them."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from src.integrations.backend_repos import BackendRepo, list_backend_repos

_OBSOLETE_ATTR = re.compile(
    r"\[Obsolete(?:\((?:\"([^\"]{0,240})\"|'([^']{0,240})')?\))?\]",
    re.I,
)
_SKIP_DEPREC_FILES = frozenset(
    {"changelog.md", "claude.md", "contributing.md", "readme.md", "license.md"}
)
_SERVICE_DEPREC = re.compile(
    r"\b(?:legacy|deprecated|obsolete)\b.*\b(?:service|api|endpoint|handler|worker|gateway|flow|format|record|policy|client|grpc|rpc)\b",
    re.I,
)
_DEPREC_COMMENT = re.compile(
    r"(?:"
    r"\bdeprecated\b|\bobsolete\b|\blegacy\b(?:\s+(?:service|api|endpoint|flow|handler|worker|client))?|"
    r"\bsunset\b|\beol\b|end-of-life|"
    r"\bremoved in\b|\breplaced by\b|\buse\s+[A-Z]\w+(?:\.\w+)*\s+instead"
    r")",
    re.I,
)
_DEPREC_CONFIG = re.compile(
    r'["\']?(?:deprecated|obsolete|isLegacy|legacy)["\']?\s*[:=]\s*(?:true|"yes"|1)\b',
    re.I,
)
_LEGACY_PATH = re.compile(r"(?:^|[/\\])(?:legacy|deprecated|obsolete|old-api|old_api)(?:[/\\]|$)", re.I)
_LEGACY_SYMBOL = re.compile(
    r"\b(?:Legacy|Deprecated|Obsolete)(?:[A-Z][A-Za-z0-9]+|[A-Za-z0-9]+)\b",
)
_REPLACEMENT_HINT = re.compile(
    r"(?:use|replaced by|superseded by|migrate to)\s+([A-Za-z][A-Za-z0-9_.]+)",
    re.I,
)
_GRPC_DEPREC = re.compile(r"^\s*rpc\s+(\w+).*\bdeprecated\b", re.I | re.M)
_PROJECT_LEGACY = re.compile(r"(?:Legacy|Deprecated|Obsolete|Old)", re.I)


@dataclass
class DeprecationSignal:
    repo_id: str
    kind: str
    symbol: str
    file_path: str
    line: int
    excerpt: str
    replacement_hint: str = ""
    related_repos: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "repo_id": self.repo_id,
            "kind": self.kind,
            "symbol": self.symbol,
            "file_path": self.file_path,
            "line": self.line,
            "excerpt": self.excerpt,
            "replacement_hint": self.replacement_hint,
            "related_repos": self.related_repos,
        }


def _hint_from_message(message: str) -> str:
    if not message:
        return ""
    match = _REPLACEMENT_HINT.search(message)
    return match.group(1) if match else message[:120]


def _line_excerpt(lines: list[str], idx: int, *, radius: int = 1) -> str:
    start = max(0, idx - radius)
    end = min(len(lines), idx + radius + 1)
    chunk = " ".join(line.strip() for line in lines[start:end] if line.strip())
    return chunk[:240]


def _related_repos_from_text(text: str, *, self_id: str) -> list[str]:
    blob = text.lower()
    hits: list[str] = []
    for repo in list_backend_repos():
        if repo.id == self_id:
            continue
        group, name = repo.id.split("/", 1)
        tokens = [
            repo.id.lower(),
            name.lower(),
            name.lower().replace(".", "-"),
            name.lower().replace(".", ""),
            group.lower(),
        ]
        if any(tok and tok in blob for tok in tokens):
            hits.append(repo.id)
    return sorted(set(hits))[:8]


def extract_deprecation_signals(
    repo: BackendRepo,
    repo_path: Path,
    files: list[Path],
) -> list[DeprecationSignal]:
    """Tier-1 deprecation/legacy signals from source and project layout."""
    signals: list[DeprecationSignal] = []
    seen: set[tuple[str, str, int]] = set()

    def add(kind: str, symbol: str, rel: str, line_no: int, excerpt: str, hint: str = "") -> None:
        key = (kind, rel, line_no)
        if key in seen:
            return
        seen.add(key)
        related = _related_repos_from_text(f"{symbol} {excerpt} {hint}", self_id=repo.id)
        signals.append(
            DeprecationSignal(
                repo_id=repo.id,
                kind=kind,
                symbol=symbol[:120] or kind,
                file_path=rel,
                line=line_no,
                excerpt=excerpt,
                replacement_hint=hint[:160],
                related_repos=related,
            )
        )

    for f in files:
        rel = str(f.relative_to(repo_path))
        if _LEGACY_PATH.search(rel):
            add("legacy_path", rel.split("/")[-1], rel, 0, rel, "")

        name = f.name
        name_lower = name.lower()
        skip_comment_file = name_lower in _SKIP_DEPREC_FILES
        is_markdown = f.suffix.lower() == ".md"

        if name.endswith(".csproj") and _PROJECT_LEGACY.search(name):
            add("legacy_project", name, rel, 0, rel, "")

        if f.suffix.lower() not in {".cs", ".proto", ".md", ".json", ".yaml", ".yml", ".csproj"}:
            continue
        if f.stat().st_size > 400_000:
            continue
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        lines = text.splitlines()
        for idx, line in enumerate(lines, start=1):
            for match in _OBSOLETE_ATTR.finditer(line):
                msg = match.group(1) or match.group(2) or ""
                add(
                    "csharp_obsolete",
                    msg.split(".")[0] if msg else "Obsolete",
                    rel,
                    idx,
                    _line_excerpt(lines, idx - 1),
                    _hint_from_message(msg),
                )
            if not skip_comment_file and _DEPREC_COMMENT.search(line):
                if is_markdown and not _SERVICE_DEPREC.search(line) and "[Obsolete" not in line:
                    pass
                else:
                    add("deprecation_comment", line.strip()[:80], rel, idx, _line_excerpt(lines, idx - 1))
            for sym in _LEGACY_SYMBOL.findall(line):
                add("legacy_symbol", sym, rel, idx, _line_excerpt(lines, idx - 1))
            if _DEPREC_CONFIG.search(line):
                add("deprecated_config", line.strip()[:80], rel, idx, _line_excerpt(lines, idx - 1))

        for match in _GRPC_DEPREC.finditer(text):
            add("grpc_deprecated", match.group(1), rel, 0, match.group(0)[:160])

    return signals[:80]


def build_cross_repo_relations(signals: list[DeprecationSignal]) -> list[dict[str, Any]]:
    """Link deprecation signals that share replacement hints or cross-repo refs."""
    relations: list[dict[str, Any]] = []
    by_hint: dict[str, list[DeprecationSignal]] = {}
    for sig in signals:
        hint = (sig.replacement_hint or "").strip().lower()
        if len(hint) >= 4:
            by_hint.setdefault(hint, []).append(sig)

    for hint, group in by_hint.items():
        if len(group) < 2:
            continue
        repos = sorted({g.repo_id for g in group})
        if len(repos) > 1:
            relations.append(
                {
                    "type": "shared_replacement",
                    "hint": hint,
                    "repos": repos,
                    "signals": [g.to_dict() for g in group[:6]],
                }
            )

    for sig in signals:
        for related in sig.related_repos:
            relations.append(
                {
                    "type": "cross_repo_reference",
                    "from_repo": sig.repo_id,
                    "to_repo": related,
                    "kind": sig.kind,
                    "symbol": sig.symbol,
                    "file_path": sig.file_path,
                    "replacement_hint": sig.replacement_hint,
                }
            )

    deduped: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    for row in relations:
        key = str(sorted(row.items()))
        if key in seen_keys:
            continue
        seen_keys.add(key)
        deduped.append(row)
    return deduped[:200]


def deprecation_section_markdown(signals: list[DeprecationSignal]) -> str:
    if not signals:
        return "\n".join(
            [
                "## Deprecated / legacy signals",
                "",
                "_No `[Obsolete]`, legacy paths, or explicit deprecation markers found in tier-1 scan._",
                "",
            ]
        )

    lines = [
        "## Deprecated / legacy signals",
        "",
        "Tier-1 detection: `[Obsolete]`, legacy folders/projects, deprecation comments, config flags.",
        "",
        "| Kind | Symbol / hint | File | Related repos |",
        "| --- | --- | --- | --- |",
    ]
    for sig in signals[:25]:
        related = ", ".join(f"`{r}`" for r in sig.related_repos) if sig.related_repos else "—"
        symbol = sig.symbol
        if sig.replacement_hint and sig.replacement_hint not in symbol:
            symbol = f"{symbol} → _{sig.replacement_hint}_"
        loc = f"`{sig.file_path}`" + (f":{sig.line}" if sig.line else "")
        lines.append(f"| {sig.kind} | {symbol[:100]} | {loc} | {related} |")
    if len(signals) > 25:
        lines.append(f"\n_+ {len(signals) - 25} more — see [[Deprecated-Services-Map]]._")
    lines.append("")
    return "\n".join(lines)


def build_deprecation_map_markdown(
    *,
    branch: str,
    repo_summaries: list[dict[str, Any]],
    all_signals: list[DeprecationSignal],
    relations: list[dict[str, Any]],
    skipped_repos: list[dict[str, Any]] | None = None,
) -> str:
    scan_date = repo_summaries[0].get("scanned_at", "")[:10] if repo_summaries else ""
    lines = [
        "# Deprecated services & legacy logic",
        "",
        f"Cross-repo map from tier-1 backend scans (`develop` default · `main` where configured in `config/backend_repos.yaml`).",
        "",
        "## Summary",
        "",
        f"- Repos scanned: **{len(repo_summaries)}**",
        f"- Deprecation signals: **{len(all_signals)}**",
        f"- Cross-repo relations: **{len(relations)}**",
        "",
        "See per-repo detail in `References/Business/Codebase/*.md`.",
        "",
    ]
    skipped = skipped_repos or []
    if skipped:
        lines.extend(
            [
                "## Repos not scanned (branch checkout failed)",
                "",
                "These repos were **skipped** — could not checkout the configured scan branch.",
                "",
                "| Repo | HEAD branch | Status |",
                "| --- | --- | --- |",
            ]
        )
        for row in skipped:
            lines.append(
                f"| `{row.get('id')}` | `{row.get('branch') or '?'}` | {row.get('status')} |"
            )
        lines.append("")

    lines.extend(
        [
            "## By repository",
            "",
            "| Repo | Branch | Signals | Top kinds | Vault scan |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for row in sorted(repo_summaries, key=lambda r: r.get("repo_id") or ""):
        kinds = ", ".join(row.get("deprecation_kinds") or []) or "—"
        lines.append(
            f"| `{row.get('repo_id')}` | `{row.get('branch')}` | {row.get('deprecation_count', 0)} "
            f"| {kinds} | `{row.get('vault_path')}` |"
        )

    if all_signals:
        lines.extend(["", "## Signals (sample)", ""])
        for sig in all_signals[:60]:
            rel = f"`{sig.file_path}`" + (f":{sig.line}" if sig.line else "")
            hint = f" → _{sig.replacement_hint}_" if sig.replacement_hint else ""
            related = ", ".join(f"`{r}`" for r in sig.related_repos) if sig.related_repos else "—"
            lines.append(
                f"- **{sig.repo_id}** · `{sig.kind}` · {sig.symbol[:80]}{hint} · {rel} · related: {related}"
            )
        if len(all_signals) > 60:
            lines.append(f"\n_+ {len(all_signals) - 60} more signals omitted._")

    if relations:
        lines.extend(["", "## Cross-repo relations", ""])
        for rel in relations[:40]:
            if rel.get("type") == "shared_replacement":
                lines.append(
                    f"- **Shared replacement** `{rel.get('hint')}` across "
                    f"{', '.join('`'+r+'`' for r in rel.get('repos') or [])}"
                )
            else:
                lines.append(
                    f"- **Reference** `{rel.get('from_repo')}` → `{rel.get('to_repo')}` "
                    f"({rel.get('kind')}: {str(rel.get('symbol') or '')[:60]})"
                )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- `[csharp_obsolete]` — C# `[Obsolete]` attribute; check replacement hint.",
            "- `[legacy_path]` / `[legacy_project]` — folder or project name suggests sunset code path.",
            "- `[cross_repo_reference]` — deprecated code mentions another backend repo (possible migration target).",
            "- Tier-1 only — validate with owners before decommissioning.",
            "",
        ]
    )
    return "\n".join(lines)
