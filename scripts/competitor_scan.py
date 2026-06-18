#!/usr/bin/env python3
"""Public competitor research → vault gap docs."""

from __future__ import annotations

import argparse
import json
import sys

from src.integrations.competitor_research import run_competitor_scan


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch-only", action="store_true")
    parser.add_argument("--no-synthesize", action="store_true")
    parser.add_argument("--local-only", action="store_true", help="Skip Claude vault rebuild; use intel cache + local LLM")
    parser.add_argument("--no-graphify", action="store_true")
    args = parser.parse_args()
    result = run_competitor_scan(
        fetch=True,
        synthesize=not args.no_synthesize and not args.fetch_only,
        refresh_graphify=not args.no_graphify,
        prefer_claude=False if args.local_only else None,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
