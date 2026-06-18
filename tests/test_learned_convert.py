"""Tests for learned convert preferences."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.learned_convert import (
    boost_team_scores,
    extract_keywords,
    record_convert_preference,
)
from src.integrations.vault_convert_planner import plan_vault_convert

TEAMS = ["Mobile", "Frontend", "Backend", "QA", "General", "Tech", "Weeklies"]


class LearnedConvertTests(unittest.TestCase):
    def test_extract_keywords(self) -> None:
        words = extract_keywords("Player architecture", "KMP Android player buffering")
        self.assertIn("player", words)
        self.assertIn("android", words)

    @patch("src.integrations.learned_convert._load")
    @patch("src.integrations.learned_convert._save")
    def test_record_preference(self, mock_save: object, mock_load: object) -> None:
        mock_load.return_value = {"entries": []}
        entry = record_convert_preference(
            title="Player QA",
            body="Manual player scenarios for Android",
            team="QA",
            topic="player",
            template="mirror",
            translated=True,
        )
        self.assertEqual(entry["team"], "QA")
        mock_save.assert_called_once()

    @patch("src.integrations.learned_convert._load")
    def test_boost_team_scores(self, mock_load: object) -> None:
        mock_load.return_value = {
            "entries": [
                {
                    "team": "QA",
                    "keywords": ["player", "manual", "scenarios"],
                }
            ]
        }
        scores = [("Mobile", 2), ("QA", 1), ("General", 0)]
        boosted = boost_team_scores(scores, "Player manual scenarios checklist")
        self.assertEqual(boosted[0][0], "QA")
        self.assertGreater(boosted[0][1], scores[1][1])

    @patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS)
    @patch("src.integrations.learned_convert._load")
    def test_planner_uses_learned_preference(self, mock_load: object, _teams: object) -> None:
        mock_load.return_value = {
            "entries": [
                {
                    "team": "QA",
                    "keywords": ["validation", "manual", "scenarios"],
                }
            ]
        }
        raw = "# Validation notes\n\nManual scenarios for checkout."
        r = plan_vault_convert(raw)
        assert r["plan"] is not None
        self.assertEqual(r["plan"]["team"], "QA")


if __name__ == "__main__":
    unittest.main()
