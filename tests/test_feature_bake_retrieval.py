"""Feature bake retrieval efficiency."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.feature_bake import FEATURE_CONTEXT_MAX, _business_retrieval_context


class FeatureBakeRetrievalTests(unittest.TestCase):
    @patch("src.integrations.feature_bake.build_gap_research_plan", return_value="checklist")
    @patch("src.integrations.feature_bake.competitor_corpus_snippet", return_value="")
    @patch("src.integrations.feature_bake.build_retrieval_context", return_value="ranked only")
    @patch("src.integrations.feature_bake.graphify_query_enriched")
    def test_no_bulk_business_dump(self, mock_graphify, mock_build, _comp, _plan) -> None:
        mock_graphify.return_value = {"documents": [{"vault_path": "References/Business/Foo.md"}]}

        context, result = _business_retrieval_context("offline mobile downloads")

        self.assertIn("ranked only", context)
        self.assertIn("checklist", context)
        self.assertIn("Filmnet product model", context)
        self.assertIn("filmnet.ir", context)
        self.assertTrue(result.get("feature_mode"))
        mock_build.assert_called_once()
        _args, kwargs = mock_build.call_args
        self.assertLessEqual(kwargs["max_chars"], FEATURE_CONTEXT_MAX)
        self.assertLessEqual(kwargs["max_docs"], 8)


if __name__ == "__main__":
    unittest.main()
