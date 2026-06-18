"""Vault write chat parsing and native notes."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.vault_write_chat import parse_vault_write_message, try_handle_vault_write_chat


class VaultWriteChatTests(unittest.TestCase):
    def test_vault_cmd_with_body(self) -> None:
        req = parse_vault_write_message(
            "vault: Player architecture team=Mobile topic=player\n\n# Player\n\nLayering notes."
        )
        self.assertIsNotNone(req)
        assert req is not None
        self.assertEqual(req.team, "Mobile")
        self.assertEqual(req.topic, "player")
        self.assertIn("Layering", req.body)

    def test_convert_intent(self) -> None:
        msg = """convert this raw doc to our perfect obsidian format

# Weekly standup

Notes from the meeting."""
        req = parse_vault_write_message(msg)
        self.assertIsNotNone(req)
        assert req is not None
        self.assertEqual(req.title, "Weekly standup")

    def test_write_integration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            templates = Path(tmp) / "Templates"
            templates.mkdir()
            (templates / "Filmnet mirrored note.md").write_text(
                "---\nteam: General\n---\n\n# {{title}}\n\n## Summary\n\n## Links\n",
                encoding="utf-8",
            )
            with patch("src.integrations.vault_native.vault_root_path", return_value=Path(tmp)):
                with patch("src.integrations.vault_templates.vault_root_path", return_value=Path(tmp)):
                    with patch("src.integrations.vault_native._register_manifest"):
                        r = try_handle_vault_write_chat(
                            "vault: Test note\n\nHello **world**."
                        )
        self.assertIsNotNone(r)
        assert r is not None
        self.assertEqual(r.route, "vault_write")
        self.assertIn("Test-note.md", r.reply)


if __name__ == "__main__":
    unittest.main()
