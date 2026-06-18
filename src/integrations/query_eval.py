"""Golden query eval — tier-1 routing smoke (0 LLM)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.integrations.query_router import route_query

_FIXTURE = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "query_golden.json"


def load_golden_queries() -> list[dict[str, Any]]:
    if not _FIXTURE.is_file():
        return []
    return json.loads(_FIXTURE.read_text(encoding="utf-8"))


def eval_query_case(case: dict[str, Any]) -> tuple[bool, str]:
    question = str(case.get("question") or "").strip()
    if not question:
        return False, "empty question"

    result = route_query(question)
    route = str(result.get("query_route") or "")
    docs = result.get("documents") or []

    expect_route = case.get("expect_route_contains")
    if expect_route and expect_route not in route:
        return False, f"route {route!r} missing {expect_route!r}"

    min_docs = int(case.get("min_docs") or 0)
    if min_docs and len(docs) < min_docs:
        return False, f"expected >={min_docs} docs, got {len(docs)}"

    return True, route or "ok"


def run_golden_eval() -> dict[str, Any]:
    cases = load_golden_queries()
    results: list[dict[str, Any]] = []
    passed = 0
    for case in cases:
        ok, detail = eval_query_case(case)
        if ok:
            passed += 1
        results.append(
            {
                "id": case.get("id"),
                "question": case.get("question"),
                "ok": ok,
                "detail": detail,
            }
        )
    return {
        "total": len(cases),
        "passed": passed,
        "failed": len(cases) - passed,
        "results": results,
    }
