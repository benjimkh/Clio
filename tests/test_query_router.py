"""Query router — relevance guard and layered search."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.graphify_query_result import graphify_query_enriched
from src.integrations.query_router import (
    graphify_result_relevant,
    route_query,
    salient_terms,
    vault_text_query_result,
)


class QueryRouterTests(unittest.TestCase):
    def test_salient_terms_strips_who_is(self) -> None:
        self.assertEqual(salient_terms("who is farzan"), ["farzan"])
        self.assertIn("merge", salient_terms("who may merge to main"))

    def test_graphify_irrelevant_for_farzan(self) -> None:
        fake = {
            "documents": [
                {
                    "source_file": "Tech/root/DETEKT_GUIDE.md",
                    "vault_path": "Filmnet/Tech/root/DETEKT_GUIDE.md",
                    "sections": [{"label": "Who may merge / push to main?", "location": "L86"}],
                }
            ],
            "summary": {"starts": ["Who may merge / push to main?"]},
        }
        self.assertFalse(graphify_result_relevant("who is farzan", fake))

    def test_graphify_relevant_for_detekt(self) -> None:
        fake = {
            "documents": [
                {
                    "source_file": "Tech/root/DETEKT_GUIDE.md",
                    "sections": [{"label": "Running Detekt", "location": "L33"}],
                }
            ],
            "summary": {"starts": ["Detekt"]},
        }
        self.assertTrue(graphify_result_relevant("what is detekt", fake))

    def test_route_rejects_bad_graphify_with_fallback(self) -> None:
        detekt_raw = (
            "Traversal: BFS depth=2 | Start: ['Who may merge / push to main?'] | 7 nodes found\n\n"
            "NODE Who may merge / push to main? [src=Filmnet/Tech/root/DETEKT_GUIDE.md loc=L86 community=29]\n"
        )
        manifest = {
            "files": {
                "k|teams.md": {
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "source_path": "teams.md",
                }
            }
        }

        with patch("src.integrations.graphify_bridge.graphify_query", return_value=detekt_raw):
            with patch("src.integrations.vault_browser.read_cache", return_value=manifest):
                with patch(
                    "src.integrations.entity_query._load_body",
                    return_value="**Name:** Farzan Dalaee\nCTO\n",
                ):
                    result = route_query("who is farzan")
        self.assertTrue(
            str(result.get("query_route", "")).startswith("hybrid_")
            or result.get("query_fallback")
            or result.get("query_route") in {"person_search", "person_index"}
            or result.get("entity_query")
        )
        paths = [d.get("vault_path", "") for d in result.get("documents") or []]
        self.assertFalse(any("DETEKT" in p for p in paths))

    def test_bare_name_routes_to_person_search(self) -> None:
        manifest = {
            "files": {
                "k|teams.md": {
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "source_path": "teams.md",
                }
            }
        }
        with patch("src.integrations.vault_browser.read_cache", return_value=manifest):
            with patch(
                "src.integrations.entity_query._load_body",
                return_value="**Name:** Farzan Dalaee\nCTO\n",
            ):
                result = route_query("Farzan dalaie")
        self.assertTrue(str(result.get("query_route", "")).startswith("hybrid_person"))
        self.assertIn("farzan", str(result.get("headline") or "").lower())

        history = [
            {"role": "user", "content": "who is farzan"},
            {"role": "assistant", "content": "**Farzan — Farzan Dalaee**\n\n### teams-organization.md\n"},
        ]
        manifest = {
            "files": {
                "k|teams.md": {
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "source_path": "teams.md",
                }
            }
        }
        with patch("src.integrations.vault_browser.read_cache", return_value=manifest):
            with patch(
                "src.integrations.entity_query._load_body",
                return_value="**Name:** Farzan Dalaee\nCTO\n",
            ):
                result = route_query("who is he?", history=history)
        self.assertTrue(str(result.get("query_route", "")).startswith("hybrid_person"))
        headline = str(result.get("headline") or "").lower()
        self.assertIn("farzan", headline)
        paths = [d.get("vault_path", "") for d in result.get("documents") or []]
        self.assertFalse(any("precache" in p.lower() for p in paths))


if __name__ == "__main__":
    unittest.main()
