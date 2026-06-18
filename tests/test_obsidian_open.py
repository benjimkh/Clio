"""Open Obsidian vault from dashboard."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.obsidian_open import open_obsidian_vault


class ObsidianOpenTests(unittest.TestCase):
    @patch("src.integrations.obsidian_open.platform.system", return_value="Darwin")
    @patch("src.integrations.obsidian_open.bootstrap_obsidian_vault")
    @patch("src.integrations.obsidian_open.subprocess.run")
    @patch.object(Path, "is_dir", return_value=True)
    def test_open_obsidian_uri(
        self,
        _mock_is_dir: unittest.mock.MagicMock,
        mock_run: unittest.mock.MagicMock,
        _boot: unittest.mock.MagicMock,
        _plat: unittest.mock.MagicMock,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            vault.mkdir()
            out = open_obsidian_vault(vault_path=vault)
        self.assertTrue(out["ok"])
        self.assertEqual(out["method"], "obsidian-uri")
        mock_run.assert_called_once()
        self.assertIn("obsidian://open", mock_run.call_args[0][0][1])


if __name__ == "__main__":
    unittest.main()
