"""Query answer cache — auto-save synth, 0-token replay."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.query_answer_cache import lookup_cached_answer, normalize_query_key, store_cached_answer
from src.integrations.query_chat import handle_query_message


class QueryAnswerCacheTests(unittest.TestCase):
    def test_normalize_query_key(self) -> None:
        self.assertEqual(
            normalize_query_key("What's the difference between HOT and cold?"),
            "whats the difference between hot and cold",
        )

    def test_strip_sources_block(self) -> None:
        from src.integrations.query_answer_cache import format_cached_reply, strip_sources_block

        raw = "CDN rules.\n\n**Sources**\n- `old.md`"
        self.assertEqual(strip_sources_block(raw), "CDN rules.")
        formatted = format_cached_reply(
            {"answer": raw, "sources": ["References/Filmnet-KB/knowledge/systems/streaming-delivery.md"]}
        )
        self.assertIn("streaming-delivery.md", formatted)
        self.assertEqual(formatted.count("**Sources**"), 1)

    @patch("src.integrations.query_answer_cache.write_cache")
    @patch("src.integrations.query_answer_cache.read_cache")
    def test_store_and_lookup_exact(self, mock_read, mock_write) -> None:
        bucket: dict = {"entries": {}}

        def _read(_name: str) -> dict:
            return bucket

        def _write(_name: str, payload: dict) -> None:
            bucket.update(payload)

        mock_read.side_effect = _read
        mock_write.side_effect = _write

        q = "whats the difference between hot content and warm content and cold content?"
        ans = "Exclusive is hot; older exclusive is warm; other new is cold; rest is archive."
        store_cached_answer(q, ans, query_result={"query_route": "query_synth", "documents": []})

        hit = lookup_cached_answer(q)
        assert hit is not None
        self.assertEqual(hit["answer"], ans)
        self.assertEqual(hit["cache_match"], "exact")

    @patch("src.integrations.query_answer_cache.write_cache")
    @patch("src.integrations.query_answer_cache.read_cache")
    def test_skips_cache_for_backend_repo_questions(self, mock_read, mock_write) -> None:
        bucket = {
            "entries": {
                normalize_query_key("how abt ip locator"): {
                    "question": "how abt ip locator?",
                    "answer": "vague synth",
                    "sources": [],
                }
            }
        }
        mock_read.return_value = bucket
        self.assertIsNone(lookup_cached_answer("how abt ip locator?"))

    @patch("src.integrations.query_answer_cache.write_cache")
    @patch("src.integrations.query_answer_cache.read_cache")
    def test_lookup_fuzzy(self, mock_read, mock_write) -> None:
        q = "whats the difference between hot content and warm content and cold content?"
        bucket = {
            "entries": {
                normalize_query_key(q): {
                    "question": q,
                    "answer": "Cached CDN temperature rules.",
                    "hit_count": 0,
                }
            }
        }
        mock_read.return_value = bucket

        hit = lookup_cached_answer("difference between hot warm and cold content")
        assert hit is not None
        self.assertEqual(hit["cache_match"], "fuzzy")
        self.assertIn("Cached CDN", hit["answer"])

    @patch("src.integrations.query_chat.save_session")
    @patch("src.integrations.query_chat.load_session", return_value=("sid1", {"turns": []}))
    @patch("src.integrations.query_chat.auto_cache_synth_answer")
    @patch("src.integrations.query_chat.graphify_query_enriched")
    @patch("src.integrations.query_chat.synthesize_query_answer", return_value=("Synth answer.", {"total_tokens": 42}))
    @patch("src.integrations.query_chat.should_synthesize", return_value=True)
    @patch("src.integrations.query_chat.lookup_cached_answer", return_value=None)
    def test_handle_query_message_auto_caches_synth(
        self,
        _mock_lookup,
        _mock_should,
        _mock_synth,
        mock_enriched,
        mock_auto_cache,
        _mock_load,
        _mock_save,
    ) -> None:
        mock_enriched.return_value = {
            "headline": "CDN temperature",
            "query_route": "hybrid_vault_search",
            "documents": [
                {
                    "source_file": "knowledge/systems/streaming-delivery.md",
                    "vault_path": "References/Filmnet-KB/knowledge/systems/streaming-delivery.md",
                    "sections": [],
                }
            ],
        }
        result, _ = handle_query_message("hot warm cold content?")
        self.assertTrue(result.synthesized)
        mock_auto_cache.assert_called_once()

    @patch("src.integrations.query_answer_cache.write_cache")
    @patch("src.integrations.query_answer_cache.read_cache")
    def test_skips_cache_after_codebase_context(self, mock_read, mock_write) -> None:
        bucket = {
            "entries": {
                normalize_query_key("how many types of discount code do we have"): {
                    "question": "how many types of discount code do we have?",
                    "answer": "The context provided does not specify the exact number.",
                    "sources": ["References/Business/Codebase-Index.md"],
                }
            }
        }
        mock_read.return_value = bucket
        history = [
            {"role": "user", "content": "features in neptune/subscriptions?"},
            {
                "role": "assistant",
                "content": "**neptune/subscriptions** — features and capabilities:\n\n### Feature Titles",
            },
        ]
        self.assertIsNone(lookup_cached_answer("how many types of discount code do we have?", history=history))

    @patch("src.integrations.query_answer_cache.write_cache")
    @patch("src.integrations.query_answer_cache.read_cache")
    def test_skips_cache_for_repo_domain_question_without_history(self, mock_read, mock_write) -> None:
        bucket = {
            "entries": {
                normalize_query_key("how many types of discount code do we have"): {
                    "question": "how many types of discount code do we have?",
                    "answer": "The context provided does not specify.",
                    "sources": [],
                }
            }
        }
        mock_read.return_value = bucket
        self.assertIsNone(lookup_cached_answer("how many type of discount code do we have"))

    @patch("src.integrations.query_chat.save_session")
    @patch("src.integrations.query_chat.load_session", return_value=("sid1", {"turns": []}))
    @patch("src.integrations.query_chat.lookup_cached_answer")
    def test_handle_query_message_uses_cache(self, mock_lookup, _mock_load, _mock_save) -> None:
        mock_lookup.return_value = {
            "answer": "Replay from cache.",
            "sources": ["References/Filmnet-KB/knowledge/systems/streaming-delivery.md"],
            "cache_key": "hot warm cold",
            "cache_match": "exact",
        }
        result, sid = handle_query_message("hot warm cold content?")
        self.assertEqual(sid, "sid1")
        self.assertEqual(result.route, "query_cache")
        self.assertEqual(result.usage["total_tokens"], 0)
        self.assertIn("Replay from cache", result.reply)


    @patch("src.integrations.codebase_repo_query.resolve_codebase_topic_turn")
    @patch("src.integrations.query_answer_cache.write_cache")
    @patch("src.integrations.query_answer_cache.read_cache")
    def test_followup_uses_topic_not_stale_cache(self, mock_read, mock_write, mock_topic) -> None:
        mock_read.return_value = {
            "entries": {
                normalize_query_key("how many types of discount code do we have"): {
                    "question": "how many types of discount code do we have?",
                    "answer": "The context provided does not specify the exact number.",
                    "sources": [],
                }
            }
        }
        reply = "**neptune/subscriptions** — discount types from vault"
        mock_topic.return_value = (
            {
                "tier1_answer": reply,
                "query_route": "codebase_topic",
                "documents": [],
                "summary": {},
                "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
            },
            reply,
            None,
        )
        history = [
            {"role": "user", "content": "features in neptune/subscriptions?"},
            {
                "role": "assistant",
                "content": "**neptune/subscriptions** — features and capabilities:\n\n### Feature Titles",
            },
        ]
        result, _ = handle_query_message("how many type of discount code do we have", history=history)
        self.assertEqual(result.route, "codebase_topic")
        self.assertIn("neptune/subscriptions", result.reply)


if __name__ == "__main__":
    unittest.main()
