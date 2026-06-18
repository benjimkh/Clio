"""handle_query_message integration tests."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.query_chat import handle_query_message


class QueryChatTests(unittest.TestCase):
    @patch("src.integrations.query_chat.save_session")
    @patch("src.integrations.query_chat.load_session", return_value=("sid1", {"turns": []}))
    @patch("src.integrations.query_chat.auto_cache_synth_answer")
    @patch("src.integrations.query_chat.lookup_cached_answer", return_value=None)
    @patch("src.integrations.query_chat.graphify_query_enriched")
    @patch("src.integrations.query_chat.synthesize_query_answer", return_value=("Farzan Dalaee leads engineering.", {"total_tokens": 88}))
    @patch("src.integrations.query_chat.should_synthesize", return_value=True)
    def test_synthesize_path(
        self,
        _mock_should,
        _mock_synth,
        mock_enriched,
        _mock_lookup,
        _mock_auto_cache,
        _mock_load,
        _mock_save,
    ) -> None:
        mock_enriched.return_value = {
            "headline": "Farzan — CTO / CPO",
            "query_route": "hybrid_person_index",
            "documents": [
                {
                    "source_file": "knowledge/company/teams-organization.md",
                    "vault_path": "People/Farzan Dalaee.md",
                    "sections": [],
                }
            ],
        }
        result, sid = handle_query_message("who is farzan?")
        self.assertEqual(sid, "sid1")
        self.assertTrue(result.synthesized)
        self.assertEqual(result.route, "query_synth")
        self.assertIn("Farzan", result.reply)
        self.assertEqual(result.usage["total_tokens"], 88)

    @patch("src.integrations.query_chat.save_session")
    @patch("src.integrations.query_chat.load_session", return_value=("sid2", {"turns": []}))
    @patch("src.integrations.query_chat.lookup_cached_answer", return_value=None)
    @patch("src.integrations.query_chat.graphify_query_enriched")
    @patch("src.integrations.query_chat.should_synthesize", return_value=False)
    def test_refs_only_path(self, _mock_should, mock_enriched, _mock_lookup, _mock_load, _mock_save) -> None:
        mock_enriched.return_value = {
            "headline": "Found in ARCH.md",
            "query_route": "hybrid_doc",
            "documents": [
                {
                    "source_file": "Tech/root/ARCH.md",
                    "vault_path": "Filmnet/Tech/root/ARCH.md",
                    "sections": [{"label": "Overview", "location": "L14"}],
                }
            ],
        }
        result, _ = handle_query_message("architecture overview")
        self.assertFalse(result.synthesized)
        self.assertEqual(result.route, "graphify")


if __name__ == "__main__":
    unittest.main()
