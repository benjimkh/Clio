#!/usr/bin/env python3
"""Clio health check."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import corpus_path, load_vault_map, vault_root_path
from src.integrations.cache_store import read_cache
from src.integrations.graphify_bridge import is_available
from src.integrations.query_eval import run_golden_eval


def main() -> int:
    from src.config import get_settings

    s = get_settings()
    vault = vault_root_path()
    cfg = load_vault_map()
    overview = read_cache("sync_overview.json")

    print("Clio health")
    print(f"  OK    Dashboard port: {s.clio_dashboard_port}")
    print(f"  {'OK' if vault.is_dir() else 'FAIL'}  Vault: {vault}")
    print(f"  {'OK' if cfg.get('repos') else 'WARN'}  Repos configured: {len(cfg.get('repos') or [])}")
    print(f"  {'OK' if overview.get('last_sync') else '—'}   Last sync: {overview.get('last_sync', 'never')}")
    print(f"  {'OK' if is_available() else '—'}   Graphify graph: {is_available()}")
    print(f"  —     Corpus: {corpus_path()}")

    eval_report = run_golden_eval()
    if eval_report["total"]:
        label = "OK" if eval_report["failed"] == 0 else "WARN"
        print(f"  {label}   Query smoke: {eval_report['passed']}/{eval_report['total']} golden routes")
        for row in eval_report["results"]:
            if not row["ok"]:
                print(f"         FAIL {row['id']}: {row['question']} — {row['detail']}")

    from src.integrations.model_routing import PM_ROUTE_MODELS

    print(f"  OK    PM model routes: {len(PM_ROUTE_MODELS)} defined (see model_routing.py)")

    ok = vault.is_dir()
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
