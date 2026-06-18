#!/usr/bin/env python3
"""Regenerate Filmnet/Frontend/ curated vault guides from tier-1 scans."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.integrations.frontend_vault_docs import publish_frontend_vault_docs  # noqa: E402


def main() -> int:
    result = publish_frontend_vault_docs()
    print(json.dumps(result, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
