"""Hybrid query ranker tests."""

from __future__ import annotations

import unittest

from src.integrations.query_ranker import merge_candidates, score_candidate, term_overlap


class QueryRankerTests(unittest.TestCase):
    def test_term_overlap(self) -> None:
        self.assertEqual(term_overlap(["farzan"], "farzan dalaee cto"), 1.0)
        self.assertEqual(term_overlap(["farzan", "dalaee"], "farzan only"), 0.5)

    def test_person_beats_graphify_for_farzan(self) -> None:
        person = {
            "headline": "Farzan — Farzan Dalaee",
            "documents": [
                {
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "source_file": "teams-organization.md",
                    "sections": [{"label": "Farzan Dalaee — CTO / CPO", "location": "L47"}],
                }
            ],
            "summary": {"starts": ["farzan"]},
        }
        detekt = {
            "headline": "Graph traversal complete (BFS)",
            "documents": [
                {
                    "vault_path": "Filmnet/Tech/root/DETEKT_GUIDE.md",
                    "source_file": "DETEKT_GUIDE.md",
                    "sections": [{"label": "Who may merge / push to main?", "location": "L86"}],
                }
            ],
            "summary": {"starts": ["Who may merge / push to main?"]},
        }
        merged = merge_candidates(
            "who is farzan",
            [("person_index", person), ("graphify", detekt)],
        )
        assert merged is not None
        self.assertTrue(str(merged.get("query_route", "")).startswith("hybrid_"))
        paths = [d.get("vault_path", "") for d in merged.get("documents") or []]
        self.assertIn("teams-organization", paths[0])
        self.assertFalse(any("DETEKT" in p for p in paths[:1]))

    def test_score_person_higher_than_empty_graphify(self) -> None:
        person = {
            "headline": "Farzan",
            "documents": [{"vault_path": "People/Farzan Dalaee.md", "sections": [{"label": "CTO"}]}],
            "summary": {},
        }
        graph = {"headline": "BFS", "documents": [], "summary": {}}
        self.assertGreater(
            score_candidate("farzan", "person_index", person),
            score_candidate("farzan", "graphify", graph),
        )

    def test_consult_boosts_filmnet_kb(self) -> None:
        kb = {
            "headline": "Product strategy",
            "documents": [
                {
                    "vault_path": "References/Filmnet-KB/knowledge/product/strategy.md",
                    "sections": [{"label": "Roadmap priorities", "location": "L12"}],
                }
            ],
            "summary": {},
        }
        tech = {
            "headline": "Detekt guide",
            "documents": [
                {
                    "vault_path": "Filmnet/Tech/root/DETEKT_GUIDE.md",
                    "sections": [{"label": "Lint rules", "location": "L4"}],
                }
            ],
            "summary": {},
        }
        question = "consult: recommend mobile roadmap priorities"
        self.assertGreater(
            score_candidate(question, "doc_search", kb),
            score_candidate(question, "doc_search", tech),
        )

    def test_cdn_temperature_promotes_streaming_delivery(self) -> None:
        from src.integrations.query_ranker import _cdn_temperature_kb_candidate, _is_cdn_temperature_query

        question = "whats the difference between hot content and warm content and cold content?"
        self.assertTrue(_is_cdn_temperature_query(question))
        cdn = _cdn_temperature_kb_candidate(question)
        assert cdn is not None
        qa = {
            "headline": "QA",
            "documents": [
                {
                    "vault_path": "Filmnet/QA/root/QA_UI_TEST_SCENARIOS.md",
                    "sections": [{"label": "hot warm cold content scenarios", "location": ""}],
                }
            ],
            "summary": {},
        }
        merged = merge_candidates(question, [("vault_search", cdn), ("vault_search", qa)])
        assert merged is not None
        paths = [d.get("vault_path", "") for d in merged.get("documents") or []]
        self.assertIn("streaming-delivery", paths[0])


if __name__ == "__main__":
    unittest.main()
