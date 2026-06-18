"""People wikilinks — vault notes + KB injection."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.people_wikilinks import inject_people_wikilinks, people_vault_path, write_people_vault_notes
from src.integrations.vault_writer import build_note, write_note


class PeopleWikilinksTests(unittest.TestCase):
    def test_people_vault_path(self) -> None:
        self.assertEqual(people_vault_path("Farzan Dalaee"), "People/Farzan Dalaee.md")

    def test_write_people_notes(self) -> None:
        index = {
            "people": {
                "farzan dalaee": {
                    "name": "Farzan Dalaee",
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "role": "CTO / CPO",
                    "snippet": "**Name:** Farzan Dalaee",
                    "line": 47,
                }
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("src.integrations.people_wikilinks.vault_root_path", return_value=root):
                out = write_people_vault_notes(index=index)
            self.assertEqual(out["written"], 1)
            note = (root / "People/Farzan Dalaee.md").read_text(encoding="utf-8")
            self.assertIn("Farzan Dalaee", note)
            self.assertIn("clio_generated: true", note)

    def test_inject_wikilinks_idempotent(self) -> None:
        body = "### CTO\n**Name:** Farzan Dalaee\n\nLead.\n"
        index = {
            "people": {
                "farzan dalaee": {
                    "name": "Farzan Dalaee",
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "role": "CTO / CPO",
                    "snippet": "",
                    "line": 2,
                }
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rel = "References/Filmnet-KB/knowledge/company/teams-organization.md"
            write_note(
                root / rel,
                build_note(
                    body,
                    team="General",
                    topic="filmnet-kb",
                    source_repo="k",
                    source_path="teams.md",
                    source_sha="1",
                ),
            )
            with patch("src.integrations.people_wikilinks.vault_root_path", return_value=root):
                first = inject_people_wikilinks(index=index)
                second = inject_people_wikilinks(index=index)
            self.assertEqual(first["injected"], 1)
            self.assertEqual(second["injected"], 0)
            text = (root / rel).read_text(encoding="utf-8")
            self.assertIn("[[People/Farzan Dalaee|Farzan Dalaee]]", text)


if __name__ == "__main__":
    unittest.main()
