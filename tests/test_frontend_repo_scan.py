"""Frontend repo scan tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.integrations.frontend_repos import FrontendRepo
from src.integrations.frontend_repo_scan import scan_repo


class FrontendRepoScanTests(unittest.TestCase):
    def test_scan_detects_next_package_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps(
                    {
                        "name": "demo-web",
                        "scripts": {"dev": "next dev", "build": "next build"},
                        "dependencies": {"next": "14.0.0", "react": "18.2.0"},
                    }
                ),
                encoding="utf-8",
            )
            (root / "pages").mkdir()
            (root / "pages" / "index.tsx").write_text("export default function Home() {}", encoding="utf-8")
            repo = FrontendRepo(group="scrat", name="demo", local_path_override=str(root))
            data = scan_repo(repo, root)
            self.assertIn("Next.js", " ".join(data.get("frameworks") or []))
            self.assertIn("React", " ".join(data.get("frameworks") or []))
            self.assertGreater(data.get("file_count", 0), 0)


if __name__ == "__main__":
    unittest.main()
