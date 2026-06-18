"""Vault browser API helpers."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.vault_browser import vault_read_doc, vault_search, vault_tree
from src.integrations.vault_writer import build_note, write_note


class VaultBrowserTests(unittest.TestCase):
    def test_tree_from_manifest(self) -> None:
        manifest = {
            "files": {
                "r|docs/a.md": {
                    "vault_path": "Filmnet/QA/testing/a.md",
                    "source_repo": "r",
                    "source_path": "docs/a.md",
                    "upstream_status": "active",
                },
                "r|docs/b.md": {
                    "vault_path": "Filmnet/Mobile/player/b.md",
                    "source_repo": "r",
                    "source_path": "docs/b.md",
                    "upstream_status": "active",
                },
            }
        }
        with patch("src.integrations.vault_browser.read_cache", return_value=manifest):
            with patch("src.integrations.vault_browser.load_vault_map", return_value={"teams": ["QA", "Mobile"]}):
                with patch("src.integrations.vault_browser.vault_root_path", return_value=Path("/vault")):
                    tree = vault_tree()
        self.assertEqual(tree["total"], 2)
        names = [t["name"] for t in tree["teams"]]
        self.assertIn("QA", names)
        self.assertIn("Mobile", names)

    def test_business_codebase_in_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scan = root / "References/Business/Codebase/neptune-cdn-manager.md"
            scan.parent.mkdir(parents=True, exist_ok=True)
            scan.write_text("# Backend scan\n", encoding="utf-8")
            with patch("src.integrations.vault_browser.read_cache", return_value={"files": {}}):
                with patch("src.integrations.vault_browser.load_vault_map", return_value={"teams": ["QA"]}):
                    with patch("src.integrations.vault_browser.vault_root_path", return_value=root):
                        tree = vault_tree()
            names = [t["name"] for t in tree["teams"]]
            self.assertIn("Business", names)
            business = next(t for t in tree["teams"] if t["name"] == "Business")
            topics = [t["name"] for t in business["topics"]]
            self.assertIn("Codebase", topics)
            codebase = next(t for t in business["topics"] if t["name"] == "Codebase")
            self.assertEqual(codebase["count"], 1)

    def test_backend_frontend_mirror_codebase_scans(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            backend_scan = root / "References/Business/Codebase/neptune-subscriptions.md"
            backend_scan.parent.mkdir(parents=True, exist_ok=True)
            backend_scan.write_text("# Backend scan\n", encoding="utf-8")
            frontend_scan = root / "References/Business/Frontend/scrat-indra.md"
            frontend_scan.parent.mkdir(parents=True, exist_ok=True)
            frontend_scan.write_text("# Frontend scan\n", encoding="utf-8")
            camila_scan = root / "References/Business/Frontend/scrat-camila.md"
            camila_scan.write_text("# Camila\n", encoding="utf-8")
            kmp_doc = root / "Filmnet/Mobile/development/JIRA.md"
            kmp_doc.parent.mkdir(parents=True, exist_ok=True)
            kmp_doc.write_text("# KMP\n", encoding="utf-8")
            teams_cfg = ["Mobile", "Frontend", "Backend", "QA"]
            manifest = {
                "files": {
                    "kmp|jira": {
                        "vault_path": "Filmnet/Mobile/development/JIRA.md",
                        "source_repo": "filmnet-kmp",
                    }
                }
            }
            with patch("src.integrations.vault_browser.read_cache", return_value=manifest):
                with patch("src.integrations.vault_browser.load_vault_map", return_value={"teams": teams_cfg}):
                    with patch("src.integrations.vault_browser.vault_root_path", return_value=root):
                        tree = vault_tree()
            names = [t["name"] for t in tree["teams"]]
            self.assertIn("Backend", names)
            self.assertIn("Frontend", names)
            self.assertIn("Mobile", names)
            backend = next(t for t in tree["teams"] if t["name"] == "Backend")
            frontend = next(t for t in tree["teams"] if t["name"] == "Frontend")
            mobile = next(t for t in tree["teams"] if t["name"] == "Mobile")
            self.assertEqual(backend["count"], 1)
            self.assertEqual(frontend["count"], 1)
            backend_topics = {t["name"]: t["count"] for t in backend["topics"]}
            self.assertIn("subscriptions", backend_topics)
            frontend_topics = {t["name"]: t["count"] for t in frontend["topics"]}
            self.assertIn("consumer-web", frontend_topics)
            mobile_topics = {t["name"]: t["count"] for t in mobile["topics"]}
            self.assertEqual(mobile_topics.get("Legacy"), 1)
            self.assertEqual(mobile_topics.get("New"), 1)

    def test_configured_empty_teams_in_tree(self) -> None:
        with patch("src.integrations.vault_browser.read_cache", return_value={"files": {}}):
            with patch(
                "src.integrations.vault_browser.load_vault_map",
                return_value={"teams": ["Mobile", "Backend", "Frontend"]},
            ):
                with patch("src.integrations.vault_browser.vault_root_path", return_value=Path("/empty")):
                    tree = vault_tree()
        names = [t["name"] for t in tree["teams"]]
        self.assertIn("Backend", names)
        self.assertIn("Frontend", names)
        backend = next(t for t in tree["teams"] if t["name"] == "Backend")
        self.assertEqual(backend["count"], 0)
        self.assertTrue(backend.get("configured"))

    def test_search_by_filename(self) -> None:
        manifest = {
            "files": {
                "r|docs/JIRA.md": {
                    "vault_path": "Filmnet/General/root/JIRA.md",
                    "source_path": "docs/JIRA.md",
                    "upstream_status": "active",
                }
            }
        }
        with patch("src.integrations.vault_browser.read_cache", return_value=manifest):
            with patch("src.integrations.vault_browser.vault_root_path", return_value=Path("/empty-vault")):
                with patch(
                    "src.integrations.vault_search_hybrid.augment_with_graphify",
                    side_effect=lambda payload, *_a, **_k: payload,
                ):
                    hits = vault_search("jira")
        self.assertEqual(hits["count"], 1)
        self.assertEqual(hits["results"][0]["name"], "JIRA.md")

    def test_read_doc(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rel = "Filmnet/QA/testing/note.md"
            path = root / rel
            write_note(
                path,
                build_note(
                    "# Hello",
                    team="QA",
                    topic="testing",
                    source_repo="r",
                    source_path="docs/x.md",
                    source_sha="abc",
                ),
            )
            with patch("src.integrations.vault_browser.vault_root_path", return_value=root):
                with patch("src.integrations.vault_browser.read_cache", return_value={"files": {}}):
                    doc = vault_read_doc(rel)
            self.assertEqual(doc["team"], "QA")
            self.assertIn("Hello", doc["body"])

    def test_business_team_includes_filmnet_kb(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            kb = root / "References/Filmnet-KB/product-KB/partner.md"
            kb.parent.mkdir(parents=True)
            kb.write_text("# Partner KB\n\nSSO partner flows.\n", encoding="utf-8")
            with patch("src.integrations.vault_browser.vault_root_path", return_value=root):
                with patch("src.integrations.vault_browser.read_cache", return_value={"files": {}}):
                    with patch(
                        "src.integrations.vault_search_hybrid.augment_with_graphify",
                        side_effect=lambda payload, *_a, **_k: payload,
                    ):
                        hits = vault_search("SSO partner", team="Business", limit=10)
            paths = [r["vault_path"] for r in hits["results"]]
            self.assertIn("References/Filmnet-KB/product-KB/partner.md", paths)


if __name__ == "__main__":
    unittest.main()
