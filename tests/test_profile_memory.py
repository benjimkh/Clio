"""Tests for Hermes MEMORY.md tier-1 bias."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations import profile_memory as pm


class ProfileMemoryTests(unittest.TestCase):
    def test_memory_team_boosts_farsi_qa(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mem = Path(tmp) / "MEMORY.md"
            mem.write_text(
                "- Default team for Farsi QA docs → QA\n- Weekly notes go to Weeklies\n",
                encoding="utf-8",
            )
            with patch.object(pm, "_memory_path", return_value=mem):
                boosts = pm.memory_team_boosts("راهنمای تست اپ")
            self.assertGreaterEqual(boosts.get("QA", 0), 3)

    def test_memory_context_block(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mem = Path(tmp) / "MEMORY.md"
            mem.write_text("- Prefer template weekly for standups\n", encoding="utf-8")
            with patch.object(pm, "_memory_path", return_value=mem):
                block = pm.memory_context_block()
            self.assertIn("MEMORY.md", block)
            self.assertIn("weekly", block.lower())

    def test_missing_memory_is_noop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "MEMORY.md"
            with patch.object(pm, "_memory_path", return_value=missing):
                self.assertEqual(pm.load_memory_bullets(), [])
                self.assertEqual(pm.memory_team_boosts("anything"), {})
                self.assertEqual(pm.memory_context_block(), "")


if __name__ == "__main__":
    unittest.main()
