"""Golden query routing eval."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.query_eval import eval_query_case, load_golden_queries, run_golden_eval


class QueryEvalTests(unittest.TestCase):
    def test_fixture_loads(self) -> None:
        cases = load_golden_queries()
        self.assertGreaterEqual(len(cases), 3)

    def test_eval_query_case_mocked(self) -> None:
        fake = {
            "query_route": "hybrid_person_index",
            "documents": [{"vault_path": "People/Farzan Dalaee.md", "sections": []}],
        }
        with patch("src.integrations.query_eval.route_query", return_value=fake):
            ok, detail = eval_query_case(
                {"question": "who is farzan", "expect_route_contains": "person", "min_docs": 1}
            )
        self.assertTrue(ok)
        self.assertIn("person", detail)

    def test_run_golden_eval_all_pass_mocked(self) -> None:
        def mock_route(question: str) -> dict:
            q = question.lower()
            if "farzan" in q or "detekt" in q:
                route = "hybrid_person_index" if "farzan" in q else "hybrid_doc_search"
            else:
                route = "hybrid_team_index"
            return {"query_route": route, "documents": [{"vault_path": "x", "sections": []}]}

        with patch("src.integrations.query_eval.route_query", side_effect=mock_route):
            report = run_golden_eval()
        self.assertEqual(report["failed"], 0)
        self.assertEqual(report["passed"], report["total"])


if __name__ == "__main__":
    unittest.main()
