"""Daily journal writes."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.daily_journal import (
    daily_status,
    ensure_daily_stub,
    journal_relative,
    write_daily_journal,
)
from src.integrations.vault_templates import vault_destination


class DailyJournalTests(unittest.TestCase):
    def test_vault_destination_daily_journal(self) -> None:
        path = vault_destination("daily_journal", title="2026-06-11", team="General", topic="dailies")
        self.assertEqual(path, "2026-06-11-journal.md")

    def test_write_creates_stub_and_journal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Templates").mkdir()
            (root / "Daily").mkdir()
            (root / "Templates" / "Daily link.md").write_text(
                "---\ntags:\n  - dailies\n---\n\n# {{date:YYYY-MM-DD}}\n",
                encoding="utf-8",
            )
            (root / "Templates" / "Daily journal.md").write_text(
                "---\ntags:\n  - dailies\n---\n\n# {{date:YYYY-MM-DD}}\n\n## Transcript\n\n## Journal\n\n",
                encoding="utf-8",
            )
            with patch("src.integrations.daily_journal.vault_root_path", return_value=root):
                with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                    with patch("src.integrations.daily_journal.run_post_vault_write_hooks", return_value={}):
                        out = write_daily_journal(body="First memo of the day.", date="2026-06-11")
            self.assertEqual(out["vault_path"], journal_relative("2026-06-11"))
            self.assertFalse(out["appended"])
            journal = (root / "2026-06-11-journal.md").read_text(encoding="utf-8")
            self.assertIn("First memo of the day.", journal)
            self.assertIn("## Transcript", journal)
            self.assertTrue((root / "Daily" / "2026-06-11.md").is_file())

    def test_write_auto_highlights(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Templates").mkdir()
            (root / "Daily").mkdir()
            (root / "Templates" / "Daily link.md").write_text("---\n---\n\n# {{date:YYYY-MM-DD}}\n", encoding="utf-8")
            (root / "Templates" / "Daily journal.md").write_text(
                "---\n---\n\n# {{date:YYYY-MM-DD}}\n\n## Highlights\n\n## Transcript\n\n## Journal\n\n",
                encoding="utf-8",
            )
            with patch("src.integrations.daily_journal.vault_root_path", return_value=root):
                with patch("src.integrations.daily_highlights.vault_root_path", return_value=root):
                    with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                        with patch("src.integrations.daily_journal.run_post_vault_write_hooks", return_value={}):
                            out = write_daily_journal(
                                body="Released 1.14.2 for iOS and Android.",
                                date="2026-06-11",
                                auto_highlights=True,
                            )
            self.assertTrue(out.get("highlights", {}).get("ok"))
            text = (root / "2026-06-11-journal.md").read_text(encoding="utf-8")
            self.assertIn("## Highlights", text)
            self.assertIn("1.14.2", text)

    def test_write_auto_weekly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Templates").mkdir()
            (root / "Daily").mkdir()
            (root / "Filmnet" / "Weeklies" / "2026").mkdir(parents=True)
            (root / "Templates" / "Daily link.md").write_text("---\n---\n\n# {{date:YYYY-MM-DD}}\n", encoding="utf-8")
            (root / "Templates" / "Daily journal.md").write_text(
                "---\n---\n\n# {{date:YYYY-MM-DD}}\n\n## Highlights\n\n## Transcript\n\n## Journal\n\n",
                encoding="utf-8",
            )
            (root / "Templates" / "Weekly digest.md").write_text(
                "---\n---\n\n# Weekly\n\n## To-do\n\n## Highlights\n\n## Links\n\n",
                encoding="utf-8",
            )
            with patch("src.integrations.daily_journal.vault_root_path", return_value=root):
                with patch("src.integrations.daily_highlights.vault_root_path", return_value=root):
                    with patch("src.integrations.weekly_compile.vault_root_path", return_value=root):
                        with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                            with patch("src.integrations.daily_journal.run_post_vault_write_hooks", return_value={}):
                                with patch("src.integrations.weekly_compile.run_post_vault_write_hooks", return_value={}):
                                    out = write_daily_journal(
                                        body="Shipped iOS 1.14.2 today.",
                                        date="2026-06-11",
                                        auto_highlights=True,
                                        auto_weekly=True,
                                    )
            self.assertTrue(out.get("weekly", {}).get("ok"))
            week_files = list((root / "Filmnet" / "Weeklies" / "2026").glob("Week-*.md"))
            self.assertEqual(len(week_files), 1)
            self.assertIn("[[2026-06-11]]", week_files[0].read_text(encoding="utf-8"))

    def test_write_appends_second_block(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Templates").mkdir()
            (root / "Daily").mkdir()
            (root / "Templates" / "Daily link.md").write_text("---\n---\n\n# {{date:YYYY-MM-DD}}\n", encoding="utf-8")
            (root / "Templates" / "Daily journal.md").write_text(
                "---\n---\n\n# 2026-06-11\n\n## Transcript\n\n### 09:00\n\nMorning.\n\n## Journal\n\n",
                encoding="utf-8",
            )
            (root / "2026-06-11-journal.md").write_text(
                "# 2026-06-11\n\n## Transcript\n\n### 09:00\n\nMorning.\n\n## Journal\n\n",
                encoding="utf-8",
            )
            with patch("src.integrations.daily_journal.vault_root_path", return_value=root):
                with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                    with patch("src.integrations.daily_journal.run_post_vault_write_hooks", return_value={}):
                        out = write_daily_journal(body="Afternoon update.", date="2026-06-11", append=True)
            self.assertTrue(out["appended"])
            text = (root / "2026-06-11-journal.md").read_text(encoding="utf-8")
            self.assertIn("Morning.", text)
            self.assertIn("Afternoon update.", text)

    def test_daily_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Daily").mkdir()
            (root / "Daily" / "2026-06-11.md").write_text("stub", encoding="utf-8")
            with patch("src.integrations.daily_journal.vault_root_path", return_value=root):
                status = daily_status(date="2026-06-11")
            self.assertTrue(status["stub_exists"])
            self.assertFalse(status["journal_exists"])

    def test_ensure_daily_stub_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Templates").mkdir()
            (root / "Daily").mkdir()
            (root / "Templates" / "Daily link.md").write_text("---\n---\n\n# {{date:YYYY-MM-DD}}\n", encoding="utf-8")
            with patch("src.integrations.daily_journal.vault_root_path", return_value=root):
                with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                    p1 = ensure_daily_stub(date="2026-06-11")
                    p2 = ensure_daily_stub(date="2026-06-11")
            self.assertEqual(p1, p2)
            self.assertEqual((root / "Daily" / "2026-06-11.md").read_text(encoding="utf-8").count("#"), 1)


if __name__ == "__main__":
    unittest.main()
