"""Teams index tests."""

from __future__ import annotations

import unittest

from src.integrations.teams_index import _parse_teams_from_body, normalize_team_key
from src.integrations.teams_query import parse_ownership_subject, team_query_result


SAMPLE_BODY = """
# 3. Team Directory

## Backend Team

### Team Lead
Masih Akbari

### Members
- Masih Akbari (Tech Lead / Team Lead)

### Responsibilities
- backend APIs
- payment integrations

### Current Ownership Split
- Kamran Abdi owns payment and subscription domains.

---

## Mobile Team

### Team Lead
Hossein Tahmasebi

### Responsibilities
- android apps
- ios apps
- mobile player
"""


class TeamsIndexTests(unittest.TestCase):
    def test_parse_teams(self) -> None:
        teams = _parse_teams_from_body(SAMPLE_BODY, vault_path="References/Filmnet-KB/teams-organization.md")
        names = {t["name"] for t in teams}
        self.assertIn("Backend Team", names)
        self.assertIn("Mobile Team", names)
        mobile = next(t for t in teams if t["name"] == "Mobile Team")
        self.assertEqual(mobile["lead"], "Hossein Tahmasebi")
        self.assertIn("player", mobile["keywords"])

    def test_parse_ownership_subject(self) -> None:
        self.assertEqual(parse_ownership_subject("who owns mobile player"), "mobile player")
        self.assertEqual(parse_ownership_subject("which team owns payment"), "payment")

    def test_team_query_with_index(self) -> None:
        from src.integrations.cache_store import write_cache

        write_cache(
            "teams_index.json",
            {
                "teams": {
                    normalize_team_key("Mobile Team"): {
                        "name": "Mobile Team",
                        "lead": "Hossein Tahmasebi",
                        "vault_path": "References/Filmnet-KB/teams-organization.md",
                        "line": 205,
                        "members": ["Hossein Tahmasebi"],
                        "responsibilities": ["mobile player", "android apps"],
                        "ownership": [],
                        "keywords": ["mobile", "player", "android"],
                    }
                }
            },
        )
        result = team_query_result("who owns mobile player")
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.get("query_route"), "team_index")
        self.assertIn("Mobile Team", result.get("headline") or "")


if __name__ == "__main__":
    unittest.main()
