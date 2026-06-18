#!/usr/bin/env python3
"""Deep-analyze a backend repo clone with local 14B → vault Code-analyzed features."""

from __future__ import annotations

import argparse
import json
import sys

from src.integrations.backend_repo_analyze import BackendAnalyzeError, analyze_repo
from src.integrations.backend_repos import list_backend_repos


def _resolve_repo_id(raw: str):
    needle = raw.strip().lower().replace(" ", "/")
    for repo in list_backend_repos():
        if repo.id.lower() == needle:
            return repo
        if repo.vault_slug().lower() == needle.replace("/", "-"):
            return repo
    raise SystemExit(f"Unknown repo: {raw!r} — check config/backend_repos.yaml")


def main() -> int:
    parser = argparse.ArgumentParser(description="14B code analysis → vault")
    parser.add_argument("repo", help="Repo id e.g. neptune/subscriptions")
    parser.add_argument("--force", action="store_true", help="Re-analyze even if section exists")
    parser.add_argument("--no-graphify", action="store_true")
    args = parser.parse_args()
    repo = _resolve_repo_id(args.repo)
    try:
        out = analyze_repo(repo, force=args.force, refresh_graphify=not args.no_graphify)
    except BackendAnalyzeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
