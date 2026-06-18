"""Daily doc sync job — 0 LLM."""

from __future__ import annotations

import json

from src.integrations.doc_sync import sync_all


def run_sync_docs(*, graphify: bool = True) -> dict:
    result = sync_all(run_graphify=graphify)
    try:
        from src.integrations.agent_db import run_db_maintenance

        result["agent_db_maintenance"] = run_db_maintenance()
    except Exception:
        pass
    return result


def main() -> None:
    import sys

    try:
        result = run_sync_docs()
    except Exception as exc:
        print(json.dumps({"errors": [str(exc)], "fatal": True}, indent=2))
        raise SystemExit(1) from exc
    print(json.dumps(result, indent=2))
    if result.get("errors"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
