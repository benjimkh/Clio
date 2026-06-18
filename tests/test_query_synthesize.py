"""Retrieve-then-synthesize tests."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.chat_session import load_session, merge_history, record_turn, save_session
from src.integrations.lmstudio import LMStudioError, LMStudioResult
from src.integrations.query_synthesize import (
    build_consult_retrieval_context,
    build_retrieval_context,
    should_synthesize,
    synthesize_query_answer,
)


class QuerySynthesizeTests(unittest.TestCase):
    def test_build_retrieval_context(self) -> None:
        result = {
            "headline": "Farzan — CTO",
            "query_route": "hybrid_person_index",
            "documents": [
                {
                    "vault_path": "People/Farzan Dalaee.md",
                    "sections": [{"label": "CTO / CPO", "location": ""}],
                }
            ],
        }
        ctx = build_retrieval_context(result)
        self.assertIn("Farzan", ctx)
        self.assertIn("People/Farzan Dalaee.md", ctx)

    def test_build_consult_retrieval_context_includes_filmnet_baseline(self) -> None:
        result = {
            "headline": "Shorts strategy",
            "query_route": "hybrid_doc",
            "documents": [
                {
                    "vault_path": "References/Filmnet-KB/product-KB/product-surfaces.md",
                    "sections": [{"label": "Camila", "location": "L10"}],
                }
            ],
        }
        ctx = build_consult_retrieval_context(result)
        self.assertIn("Filmnet product model", ctx)
        self.assertIn("filmnet.ir", ctx)
        self.assertIn("product-surfaces.md", ctx)

    def test_should_synthesize_skips_clarify(self) -> None:
        self.assertFalse(
            should_synthesize(
                "who is he",
                {"query_route": "person_clarify", "documents": []},
            )
        )

    @patch("src.integrations.query_synthesize.run_lmstudio")
    @patch("src.integrations.query_synthesize.get_settings")
    def test_synthesize_answer(self, mock_settings, mock_lm) -> None:
        mock_settings.return_value.clio_query_synthesize = True
        mock_settings.return_value.clio_query_synthesize_backend = "lmstudio"
        mock_lm.return_value = LMStudioResult(
            text="Farzan Dalaee is CTO / CPO.",
            model="qwen2.5-14b-instruct",
            usage={"prompt_tokens": 120, "completion_tokens": 40, "total_tokens": 160},
        )
        result = {
            "headline": "Farzan — CTO / CPO",
            "query_route": "hybrid_person_index",
            "documents": [
                {
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "sections": [{"label": "Farzan Dalaee — CTO / CPO", "location": "L47"}],
                }
            ],
        }
        with patch(
            "src.integrations.query_synthesize._load_body",
            return_value="**Name:** Farzan Dalaee\nCTO / CPO\n",
        ):
            answer, usage = synthesize_query_answer("who is farzan", result)
        self.assertIn("Farzan", answer)
        self.assertEqual(usage["total_tokens"], 160)

    @patch("src.integrations.query_synthesize.lmstudio_is_available", return_value=False)
    @patch("forge_hermes_bridge.chat.hermes_profile_ready", return_value=True)
    def test_resolve_backend_auto_hermes(self, _ready, _lm) -> None:
        from src.integrations.query_synthesize import resolve_synthesize_backend

        with patch("src.integrations.query_synthesize.get_settings") as mock_settings:
            mock_settings.return_value.clio_query_synthesize_backend = "auto"
            self.assertEqual(resolve_synthesize_backend(), "hermes")

    @patch("src.integrations.query_synthesize.run_lmstudio")
    @patch("src.integrations.query_synthesize.get_settings")
    def test_synthesize_consult_answer(self, mock_settings, mock_lm) -> None:
        from src.integrations.query_synthesize import synthesize_consult_answer

        mock_settings.return_value.clio_query_synthesize = True
        mock_settings.return_value.clio_query_synthesize_backend = "lmstudio"
        mock_lm.return_value = LMStudioResult(
            text="**Recommendation**\nFocus on mobile first.",
            model="qwen2.5-14b-instruct",
            usage={"prompt_tokens": 200, "completion_tokens": 80, "total_tokens": 280},
        )
        result = {
            "headline": "Product strategy",
            "query_route": "hybrid_doc",
            "documents": [
                {
                    "vault_path": "References/Filmnet-KB/knowledge/product/strategy.md",
                    "sections": [{"label": "Roadmap", "location": "L3"}],
                }
            ],
        }
        with patch(
            "src.integrations.query_synthesize._load_body",
            return_value="Mobile-first roadmap for Filmnet.\n",
        ):
            answer, usage = synthesize_consult_answer("consult: mobile roadmap", result)
        self.assertIn("Recommendation", answer)
        self.assertEqual(usage["total_tokens"], 280)
        mock_lm.assert_called_once()
        self.assertEqual(mock_lm.call_args.kwargs["usage_route"], "consult_synth")
        prompt = mock_lm.call_args.args[0]
        self.assertIn("Filmnet product & UX knowledge", prompt)
        self.assertIn("filmnet.ir", prompt)

    @patch("src.integrations.query_synthesize._synthesize_hermes")
    @patch("src.integrations.query_synthesize._synthesize_lmstudio")
    @patch("src.integrations.query_synthesize.get_settings")
    def test_auto_falls_back_to_hermes(self, mock_settings, mock_lm, mock_hermes) -> None:
        mock_settings.return_value.clio_query_synthesize_backend = "auto"
        mock_lm.side_effect = LMStudioError("down")
        mock_hermes.return_value = ("Answer from Hermes.", {"backend": "hermes", "total_tokens": 0})
        result = {
            "headline": "Test",
            "query_route": "hybrid_doc",
            "documents": [{"vault_path": "Filmnet/Tech/root/ARCH.md", "sections": [{"label": "x", "location": ""}]}],
        }
        with patch("src.integrations.query_synthesize._load_body", return_value="body"):
            answer, usage = synthesize_query_answer("what is arch", result, backend="auto")
        self.assertIn("Hermes", answer)
        self.assertEqual(usage["backend"], "hermes")


class ChatSessionTests(unittest.TestCase):
    def test_session_roundtrip(self) -> None:
        sid, session = load_session(None)
        record_turn(
            session,
            user="who is farzan",
            assistant="Farzan is CTO.",
            query_result={
                "query_route": "hybrid_person_index",
                "summary": {"starts": ["farzan"]},
                "documents": [{"vault_path": "People/Farzan Dalaee.md", "sections": []}],
            },
        )
        with patch("src.integrations.chat_session.write_cache") as mock_write:
            save_session(sid, session)
        self.assertEqual(session["last_entity"], "farzan")
        mock_write.assert_called_once()
        merged = merge_history(session["turns"], [])
        self.assertEqual(len(merged), 2)


if __name__ == "__main__":
    unittest.main()
