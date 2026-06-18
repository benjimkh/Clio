#!/usr/bin/env python3
"""Clone or pull filmnet-knowledge for Clio sync-docs."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

from src.config import PROJECT_ROOT, get_settings

SHARED_SUBDIR = "filmnet-knowledge"
DEFAULT_DEST = PROJECT_ROOT / "knowledge" / "shared" / SHARED_SUBDIR


def _clone_url(base_url: str, s) -> str:
    if base_url.startswith("git@"):
        return base_url if base_url.endswith(".git") else base_url + ".git"
    if not base_url.endswith(".git"):
        base_url = base_url.rstrip("/") + ".git"
    token = s.knowledge_repo_token.strip()
    if token:
        return base_url.replace("https://", f"https://x-access-token:{quote(token, safe='')}@", 1)
    return base_url


def resolve_dest() -> Path:
    settings = get_settings()
    if settings.filmnet_knowledge_path.strip():
        return Path(settings.filmnet_knowledge_path).expanduser().resolve()
    env = __import__("os").environ.get("FILMNET_KNOWLEDGE_PATH", "").strip()
    if env:
        return Path(env).expanduser().resolve()
    return DEFAULT_DEST


def main() -> int:
    load_dotenv(PROJECT_ROOT / ".env")
    settings = get_settings()
    url = settings.knowledge_repo_url.strip()
    if not url:
        print("Set KNOWLEDGE_REPO_URL in .env to sync filmnet-knowledge", file=sys.stderr)
        return 1

    dest = resolve_dest()
    dest.parent.mkdir(parents=True, exist_ok=True)
    clone_url = _clone_url(url, settings)
    is_ssh = url.startswith("git@")

    if dest.exists() and (dest / ".git").exists():
        print(f"Pulling {dest}...")
        subprocess.run(["git", "-C", str(dest), "pull", "--ff-only"], check=True)
    else:
        if dest.exists():
            shutil.rmtree(dest)
        print(f"Cloning into {dest}...")
        err = subprocess.run(["git", "clone", "--depth", "1", clone_url, str(dest)])
        if err.returncode != 0 and not is_ssh:
            subprocess.run(["git", "clone", "--depth", "1", url.rstrip("/") + ".git", str(dest)], check=True)
        elif err.returncode != 0:
            print(
                "\nClone failed. Try SSH:\n"
                "  KNOWLEDGE_REPO_URL=git@github.com:benjimkh/filmnet-knowledge.git",
                file=sys.stderr,
            )
            return 1

    md_files = list(dest.rglob("*.md"))
    print(f"Done: {len(md_files)} markdown files at {dest}")
    print("\nNext: ./run.sh sync-docs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
