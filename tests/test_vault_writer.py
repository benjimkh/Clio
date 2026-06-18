"""Vault note writer."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.integrations.vault_writer import build_note, mark_stale, sha256_text


class VaultWriterTests(unittest.TestCase):
    def test_build_note_has_frontmatter(self) -> None:
        note = build_note(
            "# Hi",
            team="QA",
            topic="testing",
            source_repo="filmnet-kmp",
            source_path="docs/testing/x.md",
            source_sha=sha256_text("x"),
        )
        self.assertIn("team: QA", note)
        self.assertIn("categories:", note)
        self.assertIn("created:", note)
        self.assertIn("aliases:", note)
        self.assertIn("cssclasses:", note)
        self.assertIn("clio_mirror: true", note)
        self.assertIn("# Hi", note)

    def test_mark_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "note.md"
            p.write_text(
                build_note(
                    "body",
                    team="QA",
                    topic="t",
                    source_repo="r",
                    source_path="p",
                    source_sha="abc",
                ),
                encoding="utf-8",
            )
            self.assertTrue(mark_stale(p))
            self.assertIn("upstream_status: removed", p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
