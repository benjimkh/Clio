#!/usr/bin/env python3
"""Backfill Codebase reference blocks + Codebase-Index in vault (no full rescan)."""

from __future__ import annotations

import json
import sys

from src.integrations.codebase_vault_refs import enrich_all_vault_codebase_refs


def main() -> int:
    summary = enrich_all_vault_codebase_refs()
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
