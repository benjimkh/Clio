#!/usr/bin/env python3
"""Crawl filmnet.ir once → vault UX/business baseline for Consult."""

from __future__ import annotations

import argparse
import json
import sys

from src.integrations.filmnet_site_intel import run_filmnet_site_scan


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch-only", action="store_true")
    parser.add_argument("--no-synthesize", action="store_true")
    parser.add_argument("--no-claude", action="store_true", help="Fetch + clippings only; no Claude synthesis")
    parser.add_argument("--no-graphify", action="store_true")
    args = parser.parse_args()
    result = run_filmnet_site_scan(
        fetch=True,
        synthesize=not args.no_synthesize and not args.fetch_only,
        prefer_claude=False if args.no_claude else None,
        refresh_graphify=not args.no_graphify,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
