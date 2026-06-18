#!/usr/bin/env python3
"""Scan cloned frontend repos → vault/References/Business/Frontend/."""

from __future__ import annotations

import argparse
import json
import sys

from src.integrations.frontend_repo_scan import scan_all_repos


def main() -> int:
    parser = argparse.ArgumentParser(description="Tier-1 frontend codebase scan")
    parser.add_argument("--force", action="store_true", help="Rescan even if commit unchanged")
    parser.add_argument("--graphify", action="store_true", help="Enqueue graphify after scan")
    args = parser.parse_args()

    summary = scan_all_repos(force=args.force, refresh_graphify=args.graphify)
    if "--json" in sys.argv:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(
            f"Frontend scan: {summary.get('scanned')} scanned, "
            f"{summary.get('skipped')} unchanged, "
            f"{summary.get('total')} total"
        )
        for row in summary.get("results") or []:
            print(f"  {row.get('id')}: {row.get('status')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
