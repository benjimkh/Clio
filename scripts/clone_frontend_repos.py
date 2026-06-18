#!/usr/bin/env python3
"""Clone or update all frontend repos — tier-1 manifest."""

from __future__ import annotations

import argparse
import json
import sys

from src.integrations.frontend_repos import clone_all_frontend_repos


def main() -> int:
    parser = argparse.ArgumentParser(description="Clone/pull Filmnet frontend repos")
    parser.add_argument("--branch", default=None, help="Git branch (default: develop from config)")
    parser.add_argument("--json", action="store_true", help="Print manifest JSON")
    args = parser.parse_args()

    manifest = clone_all_frontend_repos(branch=args.branch)
    if args.json:
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
    else:
        ok = manifest.get("ok_count", 0)
        total = manifest.get("repo_count", 0)
        print(f"Frontend repos: {ok}/{total} ok")
        for row in manifest.get("repos") or []:
            status = row.get("status")
            rid = row.get("id")
            sha = (row.get("commit_sha") or "")[:8]
            err = row.get("error") or ""
            line = f"  {rid}: {status} {sha}"
            if err:
                line += f" — {err[:80]}"
            print(line)
    failed = [
        r for r in manifest.get("repos") or []
        if r.get("status") not in {"cloned", "updated", "local"}
    ]
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
