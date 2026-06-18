"""Backend repo scan tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.integrations.backend_repo_scan import scan_repo
from src.integrations.backend_repos import BackendRepo


class BackendRepoScanTests(unittest.TestCase):
    def test_scan_minimal_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Program.cs").write_text(
                '[Route("api/payment")]\n[Obsolete("Use BillingApi")]\nclass PaymentDbContext {}\n',
                encoding="utf-8",
            )
            (root / "README.md").write_text("# Payment service\nHandles billing.", encoding="utf-8")
            repo = BackendRepo(group="filmnet-vod", name="payment")
            data = scan_repo(repo, root)
            self.assertGreaterEqual(data["file_count"], 2)
            self.assertIn("C#", data.get("languages") or {})
            self.assertTrue(data.get("readme_excerpt"))
            self.assertGreaterEqual(data.get("deprecation_count", 0), 1)


if __name__ == "__main__":
    unittest.main()
