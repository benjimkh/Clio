"""Vault convert planner — smart layout from pasted markdown."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.vault_convert_planner import plan_vault_convert

TEAMS = ["Mobile", "Frontend", "Backend", "QA", "General", "Tech", "Weeklies"]


class VaultConvertPlannerTests(unittest.TestCase):
    @patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS)
    def test_player_doc_mobile(self, _teams: object) -> None:
        raw = "# Player architecture\n\nKMP layering for Android and iOS player."
        r = plan_vault_convert(raw)
        self.assertTrue(r["ready"])
        assert r["plan"] is not None
        self.assertEqual(r["plan"]["team"], "Mobile")
        self.assertIn("player", r["plan"]["topic"].lower())

    @patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS)
    def test_frontmatter_team(self, _teams: object) -> None:
        raw = "---\nteam: QA\ntopic: testing\n---\n\n# UI battery\n\nManual scenarios."
        r = plan_vault_convert(raw)
        self.assertTrue(r["ready"])
        assert r["plan"] is not None
        self.assertEqual(r["plan"]["team"], "QA")
        self.assertEqual(r["plan"]["topic"], "testing")

    @patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS)
    def test_asks_when_ambiguous(self, _teams: object) -> None:
        raw = "# Notes\n\nSome generic text without strong signals."
        r = plan_vault_convert(raw)
        self.assertFalse(r["ready"])
        team_q = next(q for q in r["questions"] if q["id"] == "team")
        self.assertEqual(set(team_q["options"]), set(TEAMS))
        self.assertEqual(len(team_q["options"]), len(TEAMS))

    @patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS)
    def test_answer_resolves_team(self, _teams: object) -> None:
        raw = "# Notes\n\nGeneric text."
        r = plan_vault_convert(raw, answers={"team": "Tech"})
        self.assertTrue(r["ready"])
        assert r["plan"] is not None
        self.assertEqual(r["plan"]["team"], "Tech")


if __name__ == "__main__":
    unittest.main()
