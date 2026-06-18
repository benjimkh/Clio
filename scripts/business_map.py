#!/usr/bin/env python3
"""Regenerate Filmnet business map vault docs."""

from __future__ import annotations

import argparse
import json
import sys

from src.integrations.business_map_builder import build_business_documents


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--llm", action="store_true", help="Optional local LLM polish (scans only)")
    parser.add_argument("--no-graphify", action="store_true")
    args = parser.parse_args()
    result = build_business_documents(
        use_llm=True if args.llm else None,
        refresh_graphify=not args.no_graphify,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
