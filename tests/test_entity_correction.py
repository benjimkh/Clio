"""Entity correction loop tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.entity_correction import (
    _parse_name_fix,
    apply_entity_correction,
    is_correction_message,
    is_patch_confirmation,
)
from src.integrations.entity_overrides import apply_person_override, read_overrides, upsert_override
from src.integrations.people_index import normalize_person_key


class EntityCorrectionTests(unittest.TestCase):
    EN_CORRECTIONS = [
        "that's wrong, it's Mokhtarpour not Mokhtari",
        "no, it's Mokhtarpour not Mokhtari",
        "Mokhtarpour not Mokhtari",
        "not Mokhtari but Mokhtarpour",
        "Mokhtarpour instead of Mokhtari",
        "wrong name — should be Mokhtarpour",
        "the correct name is Mokhtarpour",
        "name is Mokhtarpour",
        "fix the name to Mokhtarpour",
    ]
    FA_CORRECTIONS = [
        "اشتباهه، Mokhtarpour نه Mokhtari",
        "نه، Mokhtarpour نه Mokhtari",
        "Mokhtarpour است نه Mokhtari",
        "نه Mokhtari بلکه Mokhtarpour",
        "اسمش Mokhtarpour است",
        "فامیلیش Mokhtarpour",
        "درستش Mokhtarpour",
        "منظورم Mokhtarpour",
        "باید Mokhtarpour باشه",
    ]
    EN_PATCH = [
        "yes, patch the doc",
        "patch the doc",
        "fix the vault",
        "update the file",
        "yes patch it",
        "apply the patch",
        "go ahead and patch",
        "yes please",
        "yes",
    ]
    FA_PATCH = [
        "بله، داک رو درست کن",
        "سند رو اصلاح کن",
        "پچ کن",
        "بله",
        "آره",
        "تاییدش کن",
        "همین رو بزن",
    ]

    def test_detect_correction(self) -> None:
        for message in self.EN_CORRECTIONS + self.FA_CORRECTIONS:
            with self.subTest(message=message):
                self.assertTrue(is_correction_message(message))
                correct, wrong = _parse_name_fix(message)
                self.assertEqual(correct, "Mokhtarpour")
                if wrong is not None:
                    self.assertEqual(wrong, "Mokhtari")

        for message in ("who is benyamin", "بنیامین کیه؟"):
            with self.subTest(message=message):
                self.assertFalse(is_correction_message(message))

    def test_detect_patch_confirmation(self) -> None:
        for message in self.EN_PATCH + self.FA_PATCH:
            with self.subTest(message=message):
                self.assertTrue(is_patch_confirmation(message))
        self.assertFalse(is_patch_confirmation("who is benyamin"))

    def test_upsert_and_apply_override(self) -> None:
        with patch("src.integrations.entity_overrides.write_cache") as mock_write:
            upsert_override(
                "benyamin",
                name="Benyamin Mokhtarpour",
                corrects="Mokhtari",
                vault_path="References/Filmnet-KB/knowledge/company/teams-organization.md",
            )
        mock_write.assert_called_once()
        with patch(
            "src.integrations.entity_overrides.read_cache",
            return_value={
                "entities": {
                    "benyamin": {
                        "name": "Benyamin Mokhtarpour",
                        "corrects": "Mokhtari",
                    }
                }
            },
        ):
            row = apply_person_override(
                {"name": "Benyamin Mokhtari", "role": "iOS"},
                entity_key="benyamin",
            )
        self.assertEqual(row["name"], "Benyamin Mokhtarpour")
        self.assertTrue(row.get("override"))

    def test_apply_correction_after_person_query(self) -> None:
        manifest = {
            "files": {
                "k|teams.md": {
                    "vault_path": "References/Filmnet-KB/knowledge/company/teams-organization.md",
                    "source_path": "teams.md",
                }
            }
        }
        body = "## Mobile Team\n### Members\n- Benyamin Mokhtari (iOS)\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            teams_path = root / "References/Filmnet-KB/knowledge/company/teams-organization.md"
            teams_path.parent.mkdir(parents=True)
            teams_path.write_text(body, encoding="utf-8")

            index = {
                "people": {
                    normalize_person_key("Benyamin Mokhtari"): {
                        "name": "Benyamin Mokhtari",
                        "vault_path": str(teams_path.relative_to(root)),
                        "line": 3,
                        "role": "Mobile Team — Member",
                        "snippet": "Benyamin Mokhtari (iOS)",
                    }
                },
                "aliases": {"benyamin": normalize_person_key("Benyamin Mokhtari")},
            }

            session = {
                "session_id": "s1",
                "turns": [],
                "last_entity": "benyamin",
                "last_query_route": "hybrid_person_index",
                "last_vault_path": str(teams_path.relative_to(root)),
            }

            with (
                patch("src.integrations.entity_correction.load_session", return_value=("s1", session)),
                patch("src.integrations.entity_correction.save_session"),
                patch("src.integrations.entity_correction.append_audit"),
                patch("src.integrations.people_index.read_people_index", return_value=index),
                patch("src.integrations.entity_overrides.read_cache", return_value={"entities": {}}),
                patch("src.integrations.entity_overrides.write_cache"),
                patch("src.integrations.approvals.queue_vault_patch") as mock_queue,
                patch("src.config.vault_root_path", return_value=root),
            ):
                mock_queue.return_value = {"id": "draft1"}
                result = apply_entity_correction(
                    "that's wrong, it's Mokhtarpour not Mokhtari",
                    session_id="s1",
                )

            self.assertTrue(result["ok"])
            self.assertEqual(result["corrected_name"], "Benyamin Mokhtarpour")
            self.assertIn("Got it", result["reply"])
            mock_queue.assert_called_once()


if __name__ == "__main__":
    unittest.main()
