"""Steph Ango template rendering for vault-native writes."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.vault_templates import (
    merge_body_into_template,
    render_native_note,
    vault_destination,
)


class VaultTemplatesTests(unittest.TestCase):
    def test_vault_destination_root_for_mirror(self) -> None:
        path = vault_destination("mirror", title="Player architecture", team="Mobile", topic="player")
        self.assertEqual(path, "Player-architecture.md")

    def test_vault_destination_reference_folder(self) -> None:
        path = vault_destination("reference", title="Perfect Days", team="General", topic="movies")
        self.assertEqual(path, "References/Perfect-Days.md")

    def test_vault_destination_weeklies_exception(self) -> None:
        path = vault_destination("weekly", title="Sprint digest", team="Weeklies", topic="2026")
        self.assertEqual(path, "Filmnet/Weeklies/2026/Sprint-digest.md")

    def test_merge_one_liner_into_summary(self) -> None:
        shell = "# Title\n\n## Summary\n\n## Details\n\n## Links\n\n"
        out = merge_body_into_template(shell, "Shipped live feature.", title="Live", template="mirror")
        self.assertIn("## Summary", out)
        self.assertIn("Shipped live feature.", out)
        self.assertIn("## Details", out)

    def test_render_preserves_template_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            templates = root / "Templates"
            templates.mkdir()
            (templates / "Filmnet mirrored note.md").write_text(
                "---\ntags:\n  - notes\ncategories:\n  - notes\nrating: null\n---\n\n"
                "# {{title}}\n\n## Summary\n\n## Details\n\n## Links\n\n",
                encoding="utf-8",
            )
            with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                note = render_native_note(
                    "mirror",
                    title="Player architecture",
                    user_body="KMP layers for Android and iOS.",
                    team="Mobile",
                    topic="player",
                )
            self.assertIn("tags:", note)
            self.assertIn("- mobile", note)
            self.assertIn("## Summary", note)
            self.assertIn("KMP layers", note)
            self.assertNotIn("clio_mirror: true", note)


if __name__ == "__main__":
    unittest.main()
