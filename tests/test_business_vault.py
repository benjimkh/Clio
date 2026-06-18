"""Business vault writer tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.business_vault import build_business_note, business_vault_path, slug_from_title, write_business_note


class BusinessVaultTests(unittest.TestCase):
    def test_business_vault_path(self) -> None:
        self.assertEqual(business_vault_path("Codebase/x.md"), "References/Business/Codebase/x.md")

    def test_slug(self) -> None:
        self.assertIn("offline", slug_from_title("Offline Download Feature"))

    @patch("src.integrations.business_vault.vault_root_path")
    def test_write_business_note(self, mock_root) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mock_root.return_value = Path(tmp)
            result = write_business_note("Test-Note.md", "# Hello", title="Test Note", refresh_graphify=False)
            self.assertTrue((Path(tmp) / result["vault_path"]).is_file())
            text = (Path(tmp) / result["vault_path"]).read_text(encoding="utf-8")
            self.assertIn("business-intel", text)
            self.assertIn("# Hello", text)

    def test_build_note_has_frontmatter(self) -> None:
        note = build_business_note("body", title="T")
        self.assertTrue(note.startswith("---"))
        self.assertIn("business", note)


if __name__ == "__main__":
    unittest.main()
