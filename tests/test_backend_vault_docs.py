"""Backend vault topic guides — tier-1 publish."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.backend_vault_docs import publish_backend_vault_docs


class BackendVaultDocsTests(unittest.TestCase):
    def test_publish_writes_topic_guides(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scan = root / "References/Business/Codebase/neptune-subscriptions.md"
            scan.parent.mkdir(parents=True, exist_ok=True)
            scan.write_text(
                "# Backend scan: neptune/subscriptions\n\n"
                "- Branch: `develop`\n"
                "- Commit: `abc123`\n\n"
                "## Entrypoints\n\n- `Program.cs`\n",
                encoding="utf-8",
            )
            with patch("src.integrations.backend_vault_docs.vault_root_path", return_value=root):
                with patch(
                    "src.integrations.backend_vault_docs.enqueue_graphify_after_write",
                    return_value={"queued": False},
                ):
                    result = publish_backend_vault_docs()
            self.assertTrue(result.get("ok"))
            self.assertGreaterEqual(result.get("written", 0), 40)
            hub = root / "Filmnet/Backend/root/README.md"
            self.assertTrue(hub.is_file())
            subs = root / "Filmnet/Backend/subscriptions/README.md"
            self.assertTrue(subs.is_file())
            self.assertIn("neptune/subscriptions", subs.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
