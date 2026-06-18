"""Obsidian vault bootstrap."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.integrations.obsidian_bootstrap import bootstrap_obsidian_vault


class ObsidianBootstrapTests(unittest.TestCase):
    def test_creates_starter_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            result = bootstrap_obsidian_vault(vault_root=vault)
            self.assertTrue((vault / ".obsidian" / "app.json").is_file())
            self.assertTrue((vault / ".obsidian" / "core-plugins.json").is_file())
            self.assertTrue((vault / "Templates").is_dir())
            self.assertIn("created", result)

    def test_idempotent_second_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            first = bootstrap_obsidian_vault(vault_root=vault)
            second = bootstrap_obsidian_vault(vault_root=vault)
            self.assertTrue(first["created"])
            self.assertEqual(second["created"], [])

    def test_app_json_ignores_graphify(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            bootstrap_obsidian_vault(vault_root=vault)
            data = json.loads((vault / ".obsidian" / "app.json").read_text(encoding="utf-8"))
            filters = data.get("userIgnoreFilters") or []
            self.assertTrue(any("graphify-out" in f for f in filters))


if __name__ == "__main__":
    unittest.main()
