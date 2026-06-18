"""Person / entity query routing."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.entity_query import (
    extract_person_name,
    parse_bare_person_name,
    parse_person_name,
    person_query_result,
    resolve_person_question,
)
from src.integrations.vault_writer import build_note, write_note


class EntityQueryTests(unittest.TestCase):
    def test_parse_who_is(self) -> None:
        self.assertEqual(parse_person_name("who is farzan"), "farzan")
        self.assertEqual(parse_person_name("Who is Farzan Dalaee?"), "Farzan Dalaee")
        self.assertEqual(parse_person_name("who is he"), "he")
        self.assertEqual(parse_person_name("بنیامین کیه؟"), "benyamin")
        self.assertEqual(parse_person_name("کیه بنیامین"), "benyamin")
        self.assertIsNone(parse_person_name("what is detekt"))

    def test_pronoun_resolves_from_history(self) -> None:
        history = [
            {"role": "user", "content": "who is farzan"},
            {"role": "assistant", "content": "**Farzan — Farzan Dalaee**\n\n### teams-organization.md\n"},
        ]
        q, clarify = resolve_person_question("who is he?", history)
        self.assertIsNone(clarify)
        assert q is not None
        self.assertIn("farzan", q.lower())

    def test_pronoun_without_history_asks_clarify(self) -> None:
        q, clarify = resolve_person_question("who is he?", [])
        self.assertIsNone(q)
        self.assertIn("Which person", clarify or "")

    def test_pronoun_resolves_from_session_entity(self) -> None:
        q, clarify = resolve_person_question("who is he?", [], last_entity="farzan")
        self.assertIsNone(clarify)
        assert q is not None
        self.assertIn("farzan", q.lower())

    def test_parse_bare_person_name(self) -> None:
        self.assertEqual(parse_bare_person_name("Farzan dalaie"), "Farzan dalaie")
        self.assertEqual(parse_bare_person_name("farzan"), "farzan")
        self.assertIsNone(parse_bare_person_name("player testing architecture"))
        self.assertIsNone(parse_bare_person_name("JIRA labels"))

    def test_extract_person_name(self) -> None:
        self.assertEqual(extract_person_name("who is farzan"), "farzan")
        self.assertEqual(extract_person_name("Farzan Dalaee"), "Farzan Dalaee")
        self.assertEqual(extract_person_name("بنیامین کیه؟"), "benyamin")

    def test_person_query_prefers_teams_org(self) -> None:
        manifest = {
            "files": {
                "k|teams.md": {
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "source_path": "knowledge/company/teams-organization.md",
                },
                "k|detekt.md": {
                    "vault_path": "Filmnet/Tech/root/DETEKT_GUIDE.md",
                    "source_path": "docs/DETEKT_GUIDE.md",
                },
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            teams_body = "### CTO / CPO\n**Name:** Farzan Dalaee\n\nProduct lead.\n"
            detekt_body = "## Who may merge / push to main?\n\nNot Farzan.\n"
            write_note(
                root / "References/Filmnet-KB/knowledge/company/teams-organization.md",
                build_note(
                    teams_body,
                    team="General",
                    topic="filmnet-kb",
                    source_repo="k",
                    source_path="teams.md",
                    source_sha="1",
                ),
            )
            write_note(
                root / "Filmnet/Tech/root/DETEKT_GUIDE.md",
                build_note(
                    detekt_body,
                    team="Tech",
                    topic="root",
                    source_repo="k",
                    source_path="detekt.md",
                    source_sha="2",
                ),
            )
            with (
                patch("src.integrations.vault_browser.read_cache", return_value=manifest),
                patch("src.integrations.vault_browser.vault_root_path", return_value=root),
                patch("src.integrations.entity_query.vault_root_path", return_value=root),
            ):
                result = person_query_result("who is farzan")
            self.assertIsNotNone(result)
            assert result is not None
            self.assertTrue(result.get("entity_query"))
            docs = result.get("documents") or []
            self.assertTrue(docs)
            self.assertIn("teams-organization", docs[0]["vault_path"])
            self.assertNotIn("DETEKT", docs[0]["vault_path"])

    def test_bare_name_person_query(self) -> None:
        manifest = {
            "files": {
                "k|teams.md": {
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "source_path": "teams.md",
                },
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            teams_body = "### CTO / CPO\n**Name:** Farzan Dalaee\n\nProduct lead.\n"
            write_note(
                root / "References/Filmnet-KB/knowledge/company/teams-organization.md",
                build_note(
                    teams_body,
                    team="General",
                    topic="filmnet-kb",
                    source_repo="k",
                    source_path="teams.md",
                    source_sha="1",
                ),
            )
            with (
                patch("src.integrations.vault_browser.read_cache", return_value=manifest),
                patch("src.integrations.vault_browser.vault_root_path", return_value=root),
                patch("src.integrations.entity_query.vault_root_path", return_value=root),
            ):
                result = person_query_result("Farzan dalaie")
            self.assertIsNotNone(result)
            assert result is not None
            self.assertIn(result.get("query_route"), {"person_search", "person_index"})
            self.assertIn("teams-organization", (result.get("documents") or [{}])[0]["vault_path"])


if __name__ == "__main__":
    unittest.main()
