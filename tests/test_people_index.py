"""People index build + lookup."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.entity_query import extract_person_name, person_query_result
from src.integrations.people_index import (
    build_people_index,
    lookup_people,
    normalize_person_key,
    write_graph_people_seeds,
)
from src.integrations.vault_writer import build_note, write_note


class PeopleIndexTests(unittest.TestCase):
    def test_normalize_person_key(self) -> None:
        self.assertEqual(normalize_person_key("Farzan Dalaee"), "farzan dalaee")

    def test_build_and_lookup(self) -> None:
        manifest = {
            "files": {
                "k|teams.md": {
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "source_path": "teams.md",
                }
            }
        }
        body = "### CTO / CPO\n**Name:** Farzan Dalaee\n\nLead.\n### Team Lead\nMasih Akbari\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_note(
                root / "References/Filmnet-KB/knowledge/company/teams-organization.md",
                build_note(
                    body,
                    team="General",
                    topic="filmnet-kb",
                    source_repo="k",
                    source_path="teams.md",
                    source_sha="1",
                ),
            )
            with (
                patch("src.integrations.people_index.vault_root_path", return_value=root),
                patch("src.integrations.people_index.write_cache"),
            ):
                index = build_people_index(manifest=manifest)
            self.assertGreaterEqual(index.get("count", 0), 2)
            with patch("src.integrations.people_index.read_people_index", return_value=index):
                hits = lookup_people("farzan")
            self.assertTrue(hits)

    def test_graph_seed_writes_headings(self) -> None:
        index = {
            "people": {
                "farzan dalaee": {
                    "name": "Farzan Dalaee",
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "role": "CTO / CPO",
                    "snippet": "**Name:** Farzan Dalaee",
                    "line": 47,
                }
            },
            "aliases": {"farzan": "farzan dalaee"},
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("src.integrations.people_index.vault_root_path", return_value=root):
                path = write_graph_people_seeds(index=index)
            assert path is not None
            text = path.read_text(encoding="utf-8")
            self.assertIn("## Farzan Dalaee", text)
            self.assertIn("CTO / CPO", text)

    def test_tell_me_about_pattern(self) -> None:
        self.assertEqual(extract_person_name("tell me about Farzan"), "Farzan")
        self.assertEqual(extract_person_name("what is Farzan's role"), "Farzan")

    def test_person_query_uses_index_first(self) -> None:
        index = {
            "people": {
                "farzan dalaee": {
                    "name": "Farzan Dalaee",
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "role": "CTO / CPO",
                    "snippet": "**Name:** Farzan Dalaee",
                    "line": 47,
                }
            },
            "aliases": {"farzan": "farzan dalaee"},
        }
        with patch("src.integrations.entity_query.lookup_people", return_value=[index["people"]["farzan dalaee"]]):
            result = person_query_result("tell me about Farzan")
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.get("query_route"), "person_index")


if __name__ == "__main__":
    unittest.main()
