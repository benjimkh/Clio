"""Tests for post-vault-write graphify hook."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.vault_write_hooks import run_post_vault_write_hooks


class VaultWriteHooksTests(unittest.TestCase):
    @patch("src.integrations.vault_write_hooks.enqueue_graphify_after_write")
    def test_graphify_async_after_write(self, mock_enqueue: object) -> None:
        mock_enqueue.return_value = {"graphify": "queued", "graphify_mode": "async"}
        out = run_post_vault_write_hooks({"vault_path": "Filmnet/QA/root/NOTE.md"})
        self.assertEqual(out["graphify"], "queued")
        mock_enqueue.assert_called_once()

    @patch("src.integrations.graphify_jobs.get_settings")
    @patch("src.integrations.graphify_jobs.graphify_update")
    @patch("src.integrations.graphify_jobs.append_audit")
    def test_graphify_sync_when_disabled(
        self, mock_audit: object, mock_update: object, mock_settings: object
    ) -> None:
        mock_settings.return_value.clio_graphify_async_after_write = False
        mock_update.return_value = {"status": "ok"}
        from src.integrations.graphify_jobs import enqueue_graphify_after_write

        out = enqueue_graphify_after_write(vault_path="Filmnet/QA/root/NOTE.md", source="test")
        self.assertEqual(out["graphify"], "ok")
        mock_update.assert_called_once()
        mock_audit.assert_called_once()

    def test_skip_graphify(self) -> None:
        out = run_post_vault_write_hooks({"vault_path": "x.md"}, graphify=False)
        self.assertEqual(out["graphify"], "skipped")


if __name__ == "__main__":
    unittest.main()
