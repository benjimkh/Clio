"""Daily highlights + weekly compile."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from src.integrations.daily_highlights import extract_highlights_rules, update_daily_highlights
from src.integrations.daily_journal import write_daily_journal
from src.integrations.weekly_compile import compile_weekly_digest, iso_week_id, list_journal_dates, scan_week_journals, week_bounds


class DailyHighlightsTests(unittest.TestCase):
    def test_extract_rules_from_timestamp_blocks(self) -> None:
        raw = "### 09:15\n\nReleased 1.14.2 for iOS.\n\n### 14:00\n\nStandup with QA."
        out = extract_highlights_rules(raw)
        self.assertIn("09:15", out)
        self.assertIn("1.14.2", out)
        self.assertIn("14:00", out)

    def test_update_highlights_on_journal(self) -> None:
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
                            write_daily_journal(body="Hotfix for Android TV.", date="2026-06-11", append=False)
                        out = update_daily_highlights(date="2026-06-11")
            self.assertEqual(out["method"], "rules")
            text = (root / "2026-06-11-journal.md").read_text(encoding="utf-8")
            self.assertIn("## Highlights", text)
            self.assertIn("Hotfix", text)


class WeeklyCompileTests(unittest.TestCase):
    def test_iso_week_bounds(self) -> None:
        d = date(2026, 6, 11)
        monday, sunday = week_bounds(d)
        self.assertEqual(monday.isoformat(), "2026-06-08")
        self.assertEqual(sunday.isoformat(), "2026-06-14")
        self.assertTrue(iso_week_id(d).startswith("2026-W"))

    def test_compile_weekly_from_journals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            templates = root / "Templates"
            templates.mkdir()
            (root / "Daily").mkdir()
            (root / "Filmnet" / "Weeklies" / "2026").mkdir(parents=True)
            (templates / "Daily link.md").write_text("---\n---\n\n# {{date:YYYY-MM-DD}}\n", encoding="utf-8")
            (templates / "Daily journal.md").write_text(
                "---\n---\n\n# {{date:YYYY-MM-DD}}\n\n## Highlights\n\n## Transcript\n\n## Journal\n\n## Links\n\n",
                encoding="utf-8",
            )
            (templates / "Weekly digest.md").write_text(
                "---\n---\n\n# Weekly digest — {{date:YYYY-MM-DD}}\n\n## To-do\n\n## Highlights\n\n## Links\n\n",
                encoding="utf-8",
            )
            journal = (
                "# 2026-06-11\n\n## Highlights\n\n- Release 1.14.2\n\n"
                "## Transcript\n\n### 10:00\n\nShipped iOS.\n\n## Journal\n\n## Links\n\n"
            )
            (root / "2026-06-11-journal.md").write_text(journal, encoding="utf-8")
            with patch("src.integrations.weekly_compile.vault_root_path", return_value=root):
                with patch("src.integrations.daily_journal.vault_root_path", return_value=root):
                    with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                        with patch("src.integrations.weekly_compile.run_post_vault_write_hooks", return_value={}):
                            status = scan_week_journals(anchor="2026-06-11")
                            self.assertEqual(status["journal_count"], 1)
                            out = compile_weekly_digest(anchor="2026-06-11", auto_extract_highlights=False)
            path = root / out["vault_path"]
            self.assertTrue(path.is_file())
            body = path.read_text(encoding="utf-8")
            self.assertIn("[[2026-06-11]]", body)
            self.assertIn("Release 1.14.2", body)

    def test_compile_refresh_existing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            templates = root / "Templates"
            templates.mkdir()
            (root / "Daily").mkdir()
            (root / "Filmnet" / "Weeklies" / "2026").mkdir(parents=True)
            (templates / "Daily link.md").write_text("---\n---\n\n# {{date:YYYY-MM-DD}}\n", encoding="utf-8")
            (templates / "Daily journal.md").write_text(
                "---\n---\n\n# {{date:YYYY-MM-DD}}\n\n## Highlights\n\n- Old\n\n## Transcript\n\n## Journal\n\n",
                encoding="utf-8",
            )
            (templates / "Weekly digest.md").write_text(
                "---\n---\n\n# Weekly\n\n## To-do\n\n## Highlights\n\nStale\n\n## Links\n\n",
                encoding="utf-8",
            )
            (root / "2026-06-11-journal.md").write_text(
                "# 2026-06-11\n\n## Highlights\n\n- Release 1.14.2\n\n## Transcript\n\nShipped.\n\n## Journal\n\n",
                encoding="utf-8",
            )
            week_path = root / "Filmnet" / "Weeklies" / "2026" / "Week-2026-W24.md"
            week_path.write_text("# Week\n\n## Highlights\n\nStale\n\n## Links\n\n", encoding="utf-8")
            with patch("src.integrations.weekly_compile.vault_root_path", return_value=root):
                with patch("src.integrations.daily_journal.vault_root_path", return_value=root):
                    with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                        with patch("src.integrations.weekly_compile.run_post_vault_write_hooks", return_value={}):
                            out = compile_weekly_digest(
                                anchor="2026-06-11",
                                auto_extract_highlights=False,
                                refresh=True,
                            )
            self.assertTrue(out["refreshed"])
            body = week_path.read_text(encoding="utf-8")
            self.assertIn("[[2026-06-11]]", body)
            self.assertIn("Release 1.14.2", body)
            self.assertNotIn("Stale", body)

    def test_list_journal_dates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "2026-06-10-journal.md").write_text("x", encoding="utf-8")
            with patch("src.integrations.weekly_compile.vault_root_path", return_value=root):
                days = list_journal_dates(date(2026, 6, 8), date(2026, 6, 14))
            self.assertEqual(days, ["2026-06-10"])


if __name__ == "__main__":
    unittest.main()
