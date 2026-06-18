"""Prose / voice-memo vault layout."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.vault_convert_planner import plan_vault_convert
from src.integrations.vault_convert_prose import (
    derive_prose_title,
    infer_topic_from_content,
    is_prose_paste,
)

TEAMS = ["Mobile", "Frontend", "Backend", "QA", "General", "Tech", "Weeklies", "DevOps"]


RELEASE_MEMO = (
    "Hello today we released version 1.14.2 for iOS and Android and the app TV. "
    "We shipped a hotfix and our version is 1.14.2."
)


class VaultConvertProseTests(unittest.TestCase):
    def test_derive_release_title(self) -> None:
        title = derive_prose_title(RELEASE_MEMO)
        self.assertIsNotNone(title)
        assert title is not None
        self.assertIn("1.14.2", title)
        self.assertIn("iOS", title)
        self.assertNotIn("Hello", title)

    def test_infer_releases_topic(self) -> None:
        topic, _ = infer_topic_from_content("Release 1.14.2", RELEASE_MEMO, {})
        self.assertEqual(topic, "releases")

    def test_is_prose(self) -> None:
        self.assertTrue(is_prose_paste(RELEASE_MEMO, {}))
        self.assertFalse(is_prose_paste("# Title\n\nBody", {}))


class VaultConvertProsePlannerTests(unittest.TestCase):
    @patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS)
    def test_release_memo_layout(self, _teams: object) -> None:
        r = plan_vault_convert(RELEASE_MEMO)
        plan = r["plan"]
        assert plan is not None
        self.assertEqual(plan["team"], "Mobile")
        self.assertEqual(plan["topic"], "releases")
        self.assertIn("1.14.2", plan["title"])
        self.assertLess(len(plan["filename"]), 48)
        self.assertNotIn("Hello_today", plan["filename"])
        self.assertTrue(any("Release memo" in h for h in r.get("hints") or []))

    @patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS)
    def test_no_hello_topic(self, _teams: object) -> None:
        r = plan_vault_convert(RELEASE_MEMO)
        assert r["plan"] is not None
        self.assertNotEqual(r["plan"]["topic"], "hello")


if __name__ == "__main__":
    unittest.main()
