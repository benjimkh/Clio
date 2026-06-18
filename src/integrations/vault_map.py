"""Load vault_map.yaml and resolve repo paths → vault paths."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from src.config import PROJECT_ROOT, load_vault_map, vault_root_path

_REPO_ENV_KEYS: dict[str, str] = {
    "filmnet-knowledge": "FILMNET_KNOWLEDGE_PATH",
}

_REPO_FALLBACKS: dict[str, Path] = {
    "filmnet-knowledge": PROJECT_ROOT.parent / "Anna" / "knowledge" / "shared" / "filmnet-knowledge",
}


@dataclass
class VaultTarget:
    team: str
    topic: str
    vault_relative: str  # under vault root, e.g. Filmnet/Mobile/player/README.md


def _topic_and_rest(remainder: str) -> tuple[str, str]:
    parts = [p for p in remainder.replace("\\", "/").split("/") if p]
    if len(parts) > 1:
        return parts[0], "/".join(parts[1:])
    if len(parts) == 1:
        return "root", parts[0]
    return "root", "index.md"


def _vault_rel(team_root: str, team: str, remainder: str) -> str:
    topic, rest = _topic_and_rest(remainder)
    return f"{team_root}/{team}/{topic}/{rest}".replace("//", "/")


def _team_for_rel(rel: str, repo_cfg: dict) -> str:
    default_team = str((repo_cfg.get("default") or {}).get("team") or "General")
    rules = sorted(repo_cfg.get("rules") or [], key=lambda r: -len(str(r.get("prefix") or "")))
    for rule in rules:
        prefix = str(rule.get("prefix") or "")
        if prefix and rel.startswith(prefix):
            return str(rule.get("team") or default_team)
    return default_team


def resolve_repo_path(repo_cfg: dict) -> Path | None:
    """Resolve local checkout for a vault_map repo entry."""
    repo_id = str(repo_cfg.get("id") or "")
    env_key = _REPO_ENV_KEYS.get(repo_id)
    if env_key:
        env_val = os.environ.get(env_key, "").strip()
        if env_val:
            path = Path(env_val).expanduser()
            if path.is_dir():
                return path.resolve()

    raw = str(repo_cfg.get("path") or "").strip()
    if raw:
        path = Path(raw).expanduser()
        if path.is_dir():
            return path.resolve()

    fallback = _REPO_FALLBACKS.get(repo_id)
    if fallback and fallback.is_dir():
        return fallback.resolve()
    return None


def resolve_vault_target(repo_rel: str, repo_cfg: dict, team_root: str) -> VaultTarget:
    rel = repo_rel.replace("\\", "/").lstrip("/")
    team = _team_for_rel(rel, repo_cfg)

    vault_prefix = str(repo_cfg.get("vault_prefix") or "").strip().rstrip("/")
    if vault_prefix:
        topic = str(repo_cfg.get("vault_topic") or "filmnet-kb")
        return VaultTarget(
            team=team,
            topic=topic,
            vault_relative=f"{vault_prefix}/{rel}",
        )

    rules = sorted(repo_cfg.get("rules") or [], key=lambda r: -len(str(r.get("prefix") or "")))
    for rule in rules:
        prefix = str(rule.get("prefix") or "")
        if prefix and rel.startswith(prefix):
            remainder = rel[len(prefix) :]
            team = str(rule.get("team") or team)
            vault_relative = _vault_rel(team_root, team, remainder)
            topic, _ = _topic_and_rest(remainder)
            return VaultTarget(team=team, topic=topic, vault_relative=vault_relative)

    default = repo_cfg.get("default") or {}
    team = str(default.get("team") or team)
    if rel.startswith("docs/"):
        remainder = rel[5:]
    else:
        remainder = rel
    vault_relative = _vault_rel(team_root, team, remainder)
    topic, _ = _topic_and_rest(remainder)
    return VaultTarget(team=team, topic=topic, vault_relative=vault_relative)


def _should_skip_repo_file(path: Path) -> bool:
    parts = set(path.parts)
    if ".git" in parts:
        return True
    if "graphify-out" in parts:
        return True
    return False


def iter_repo_doc_files(repo_cfg: dict, *, repo_path: Path | None = None) -> list[Path]:
    repo_path = repo_path or resolve_repo_path(repo_cfg)
    if not repo_path or not repo_path.is_dir():
        return []
    globs = repo_cfg.get("watch_globs") or ["docs/**/*.md"]
    found: set[Path] = set()
    for pattern in globs:
        pattern = str(pattern).replace("\\", "/")
        for p in repo_path.glob(pattern):
            if p.is_file() and not _should_skip_repo_file(p):
                found.add(p.resolve())
    return sorted(found)


def repo_rel_path(repo_root: Path, file_path: Path) -> str:
    return file_path.resolve().relative_to(repo_root.resolve()).as_posix()


def manifest_key(repo_id: str, source_rel: str) -> str:
    return f"{repo_id}|{source_rel}"
