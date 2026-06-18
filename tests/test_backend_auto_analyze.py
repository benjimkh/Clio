"""Auto repo analysis when answers are thin."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.markdown_sections import replace_or_append_section
from src.integrations.query_insufficient import answer_is_insufficient


class QueryInsufficientTests(unittest.TestCase):
    def test_detects_vague_synth(self) -> None:
        q = "What features are in neptune subscriptions?"
        reply = (
            "The repo contains features related to source code discovery. "
            "However, specific features are not detailed in the provided context."
        )
        self.assertTrue(
            answer_is_insufficient(q, {"documents": [{}]}, reply, synthesized=True)
        )

    def test_casual_repo_followup_flags_vague_synth(self) -> None:
        q = "how abt iplocator?"
        reply = (
            "The context does not provide specific information about `iplocator`. "
            "More details about iplocator are needed to provide an accurate answer."
        )
        self.assertTrue(
            answer_is_insufficient(q, {"documents": [{}]}, reply, synthesized=True)
        )

    def test_accepts_concrete_bullets(self) -> None:
        q = "What features are in neptune subscriptions?"
        reply = "\n".join(f"- Feature {i}" for i in range(8))
        self.assertFalse(
            answer_is_insufficient(q, {"documents": [{}]}, reply, synthesized=True)
        )


class MarkdownReplaceSectionTests(unittest.TestCase):
    def test_replace_or_append(self) -> None:
        body = "# Title\n\n## Business capabilities\n\n_old_\n"
        out = replace_or_append_section(body, "Code-analyzed features", "- Alpha", insert_before="Business capabilities")
        self.assertIn("Code-analyzed features", out)
        self.assertIn("- Alpha", out)
        self.assertIn("Business capabilities", out)


class AutoAnalyzeChatTests(unittest.TestCase):
    @patch("src.integrations.codebase_repo_query.resolve_codebase_feature_turn")
    @patch("src.integrations.query_chat.lookup_cached_answer", return_value=None)
    def test_auto_analyze_on_vague_synth(self, _cache, mock_resolve) -> None:
        from src.integrations.query_chat import handle_query_message

        mock_resolve.return_value = (
            {
                "query_route": "codebase_features_analyzed",
                "headline": "neptune/subscriptions — features",
                "documents": [],
                "summary": {},
                "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
                "repo_analyze": {"ok": True, "repos": ["neptune/subscriptions"]},
            },
            "_Clio analyzed local clone(s) `neptune/subscriptions` and updated the vault._\n\n- Subscription plans",
            {"backend": "repo_analyze", "total_tokens": 0},
        )
        fast, _ = handle_query_message(
            "What features are in the neptune subscriptions repo?",
            synthesize=True,
        )
        self.assertTrue(mock_resolve.called)
        self.assertIn("Subscription plans", fast.reply)
        self.assertEqual(fast.route, "codebase_features_analyzed")
        self.assertFalse(fast.synthesized)


class Ensure14bModelTests(unittest.TestCase):
    @patch("src.integrations.backend_repo_analyze.model_14b_loaded", return_value=False)
    @patch(
        "src.integrations.backend_repo_analyze.ensure_clio_14b_model",
        return_value={"ok": True, "detail": "qwen2.5-14b-instruct ready"},
    )
    def test_analyze_repo_calls_ensure_14b(self, mock_ensure, _loaded) -> None:
        from src.integrations.backend_repo_analyze import analyze_repo

        repo = type(
            "R",
            (),
            {
                "id": "neptune/subscriptions",
                "local_path": lambda self: __import__("pathlib").Path("/tmp"),
                "scan_branch": lambda self: "main",
            },
        )()

        with (
            patch("src.integrations.backend_repo_analyze.existing_analysis", return_value=""),
            patch("src.integrations.backend_repo_analyze.collect_analysis_excerpts", return_value="### x\n```\ny\n```"),
            patch("src.integrations.backend_repo_analyze._analyze_with_lmstudio", return_value="- Feature A\n" * 10),
            patch("src.integrations.backend_repo_analyze.upsert_analysis_in_vault", return_value="References/Business/Codebase/neptune-subscriptions.md"),
            patch.object(__import__("pathlib").Path, "is_dir", return_value=True),
        ):
            out = analyze_repo(repo, force=True, refresh_graphify=False)

        mock_ensure.assert_called_once()
        self.assertTrue(out["ok"])

    @patch("src.integrations.backend_repo_analyze.model_14b_loaded", return_value=False)
    @patch("src.integrations.backend_repo_analyze.ensure_clio_14b_model", return_value={"ok": False, "detail": "retry cooldown"})
    def test_analyze_repo_errors_when_14b_wont_start(self, _ensure, _loaded) -> None:
        from src.integrations.backend_repo_analyze import BackendAnalyzeError, analyze_repo

        repo = type(
            "R",
            (),
            {
                "id": "neptune/subscriptions",
                "local_path": lambda self: __import__("pathlib").Path("/tmp"),
                "scan_branch": lambda self: "main",
            },
        )()

        with (
            patch("src.integrations.backend_repo_analyze.existing_analysis", return_value=""),
            patch("src.integrations.backend_repo_analyze.collect_analysis_excerpts", return_value="### x\n```\ny\n```"),
            patch.object(__import__("pathlib").Path, "is_dir", return_value=True),
        ):
            with self.assertRaises(BackendAnalyzeError) as ctx:
                analyze_repo(repo, force=True, refresh_graphify=False)
        self.assertIn("14B not ready", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
