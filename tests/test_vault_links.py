"""Vault link resolution."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.vault_links import (
    build_link_index,
    parse_wikilink,
    resolve_vault_link,
)
from src.integrations.vault_writer import build_note, write_note


class VaultLinksTests(unittest.TestCase):
    def test_resolve_relative_md_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_note(
                root / "Filmnet/Mobile/development/a.md",
                build_note("a", team="Mobile", topic="development", source_repo="r", source_path="a", source_sha="1"),
            )
            write_note(
                root / "Filmnet/Mobile/architecture/b.md",
                build_note("b", team="Mobile", topic="architecture", source_repo="r", source_path="b", source_sha="2"),
            )
            with patch("src.integrations.vault_links.vault_root_path", return_value=root):
                idx = build_link_index()
                hit = resolve_vault_link(
                    from_path="Filmnet/Mobile/development/a.md",
                    target="../architecture/b.md",
                    index=idx,
                )
            self.assertEqual(hit, "Filmnet/Mobile/architecture/b.md")

    def test_resolve_wikilink_by_stem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_note(
                root / "Filmnet/General/root/JIRA.md",
                build_note("j", team="General", topic="root", source_repo="r", source_path="j", source_sha="1"),
            )
            with patch("src.integrations.vault_links.vault_root_path", return_value=root):
                idx = build_link_index()
                hit = resolve_vault_link(from_path="Filmnet/QA/x.md", target="JIRA", index=idx)
            self.assertEqual(hit, "Filmnet/General/root/JIRA.md")

    def test_parse_wikilink_alias(self) -> None:
        target, label = parse_wikilink("JIRA|ticket guide")
        self.assertEqual(target, "JIRA")
        self.assertEqual(label, "ticket guide")

    def test_daily_stub_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Daily").mkdir(parents=True)
            (root / "Daily/2026-06-11.md").write_text("---\ntags: []\n---\n", encoding="utf-8")
            with patch("src.integrations.vault_links.vault_root_path", return_value=root):
                idx = build_link_index()
                hit = resolve_vault_link(from_path="note.md", target="2026-06-11", index=idx)
            self.assertEqual(hit, "Daily/2026-06-11.md")


    def test_same_folder_md_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_note(
                root / "Filmnet/QA/root/CROSS_CUTTING_TESTS.md",
                build_note("see [TEST_PLAN.md](TEST_PLAN.md)", team="QA", topic="root", source_repo="r", source_path="a", source_sha="1"),
            )
            write_note(
                root / "Filmnet/QA/root/TEST_PLAN.md",
                build_note("# Plan", team="QA", topic="root", source_repo="r", source_path="b", source_sha="2"),
            )
            with patch("src.integrations.vault_links.vault_root_path", return_value=root):
                idx = build_link_index()
                hit = resolve_vault_link(
                    from_path="Filmnet/QA/root/CROSS_CUTTING_TESTS.md",
                    target="TEST_PLAN.md",
                    index=idx,
                )
            self.assertEqual(hit, "Filmnet/QA/root/TEST_PLAN.md")


    def test_resolve_people_wikilink(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_note(
                root / "People/Farzan Dalaee.md",
                build_note("# Farzan", team="Clio", topic="people", source_repo="clio", source_path="p", source_sha="1", clio_mirror=False),
            )
            with patch("src.integrations.vault_links.vault_root_path", return_value=root):
                idx = build_link_index()
                hit = resolve_vault_link(
                    from_path="References/Filmnet-KB/knowledge/company/teams-organization.md",
                    target="People/Farzan Dalaee",
                    index=idx,
                )
            self.assertEqual(hit, "People/Farzan Dalaee.md")


if __name__ == "__main__":
    unittest.main()
