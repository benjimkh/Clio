"""Write mirrored markdown + YAML frontmatter into Obsidian vault."""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

_FRONTMATTER_RE = re.compile(r"^---\s*\n.*?\n---\s*\n", re.DOTALL)


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "general"


def _title_alias(source_path: str) -> str:
    return Path(source_path).stem.replace("_", " ")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_text(path.read_text(encoding="utf-8"))


def build_note(
    body: str,
    *,
    team: str,
    topic: str,
    source_repo: str,
    source_path: str,
    source_sha: str,
    upstream_status: str = "active",
    clio_mirror: bool = True,
    title: str | None = None,
) -> str:
    synced = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    created = synced.split("T", 1)[0]
    team_slug = _slug(team)
    topic_slug = _slug(topic) if topic else "root"
    tags = ["filmnet", team_slug]
    if topic_slug not in ("root", team_slug):
        tags.append(topic_slug)
    categories = ["teams", team_slug]
    if topic_slug not in ("root",):
        categories.append(topic_slug)
    display_title = title or _title_alias(source_path)
    team_class = f"team-{_slug(team)}"
    mirror_class = "clio-mirror" if clio_mirror else "clio-native"
    lines = [
        "---",
        "tags:",
        *[f"  - {t}" for t in tags],
        "categories:",
        *[f"  - {c}" for c in categories],
        "aliases:",
        f'  - "{display_title}"',
        f"created: {created}",
        "cssclasses:",
        f"  - {team_class}",
        f"  - {mirror_class}",
        f"team: {team}",
        f"topic: {topic}",
        f"source_repo: {source_repo}",
        f"source_path: {source_path}",
        f"source_sha: {source_sha}",
        f"synced_at: {synced}",
        f"upstream_status: {upstream_status}",
        f"clio_mirror: {'true' if clio_mirror else 'false'}",
        "---",
        "",
        body.rstrip(),
        "",
    ]
    return "\n".join(lines)


def build_native_note(
    body: str,
    *,
    team: str,
    topic: str,
    title: str,
    filename: str,
) -> str:
    """Vault-native note (chat / tier-2) — Obsidian properties, not repo mirror."""
    source_path = f"manual/chat/{filename}"
    content_sha = sha256_text(body)
    return build_note(
        body,
        team=team,
        topic=topic,
        source_repo="clio",
        source_path=source_path,
        source_sha=content_sha,
        clio_mirror=False,
        title=title,
    )


def write_note(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def mark_stale(path: Path) -> bool:
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    removed_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    banner = f"> ⚠ Removed from upstream repo ({removed_at})\n\n"

    if text.startswith("---"):
        match = _FRONTMATTER_RE.match(text)
        if match:
            fm = match.group(0)
            body = text[match.end() :]
            if "upstream_status: removed" in fm:
                return False
            fm = re.sub(r"upstream_status:\s*\S+", "upstream_status: removed", fm)
            if "upstream_removed_at:" not in fm:
                fm = fm.replace("---\n", f"---\nupstream_removed_at: {removed_at}\n", 1)
            if banner.strip() not in body:
                body = banner + body.lstrip()
            path.write_text(fm + body, encoding="utf-8")
            return True

    path.write_text(
        build_note(
            banner + text,
            team="General",
            topic="stale",
            source_repo="unknown",
            source_path=str(path.name),
            source_sha="",
            upstream_status="removed",
        ),
        encoding="utf-8",
    )
    return True
