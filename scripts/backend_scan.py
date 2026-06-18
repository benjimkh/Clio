#!/usr/bin/env python3
"""Scan cloned backend repos → vault/References/Business/Codebase/."""

from __future__ import annotations

import argparse
import json
import sys

from src.integrations.backend_repo_scan import scan_all_repos


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Rescan even if SHA unchanged")
    parser.add_argument("--branch", default=None, help="Scan branch (default: develop from config)")
    parser.add_argument("--no-ensure-branch", action="store_true", help="Skip git checkout/pull")
    parser.add_argument("--synthesize", action="store_true", help="LLM capability bullets per repo")
    parser.add_argument("--graphify", action="store_true", help="Enqueue graphify after scan")
    args = parser.parse_args()
    summary = scan_all_repos(
        force=args.force,
        synthesize=args.synthesize,
        refresh_graphify=args.graphify,
        branch=args.branch,
        ensure_branch=not args.no_ensure_branch,
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
