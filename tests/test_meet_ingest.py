"""Meet ingest — VTT parse, title/date, manifest dedupe."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations import meet_ingest


class MeetIngestTests(unittest.TestCase):
    def test_parse_vtt_strips_timestamps(self) -> None:
        vtt = """WEBVTT

00:00:01.000 --> 00:00:04.000
سلام

00:00:04.000 --> 00:00:07.000
سلام
"""
        text = meet_ingest.parse_vtt(vtt)
        self.assertEqual(text, "سلام")

    def test_parse_meet_title_from_filename(self) -> None:
        title = meet_ingest.parse_meet_title("Meet Recording - Sprint planning (2026-06-11).mp4")
        self.assertEqual(title, "Sprint planning")

    def test_parse_meet_date_from_name(self) -> None:
        day = meet_ingest.parse_meet_date("Meet Recording - standup 2026-06-11.mp4")
        self.assertEqual(day, "2026-06-11")

    def test_is_processed_tracks_manifest(self) -> None:
        sid = "test:unit:123"
        with patch.object(meet_ingest, "read_cache", return_value={"files": {}}):
            self.assertFalse(meet_ingest.is_processed(sid))
        with patch.object(meet_ingest, "read_cache", return_value={"files": {sid: {"vault_path": "x.md"}}}):
            self.assertTrue(meet_ingest.is_processed(sid))

    def test_ingest_vtt_writes_meeting_note(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vtt = Path(tmp) / "Meet Recording - demo 2026-06-11.vtt"
            vtt.write_text(
                "WEBVTT\n\n00:00:00.000 --> 00:00:02.000\nجلسه تست\n",
                encoding="utf-8",
            )
            sid = "test:vtt:demo"
            fake_meeting = {"vault_path": "demo-meeting.md", "title": "demo — 2026-06-11"}
            with (
                patch.object(meet_ingest, "is_processed", return_value=False),
                patch.object(meet_ingest, "mark_processed"),
                patch.object(meet_ingest, "append_audit"),
                patch.object(meet_ingest, "ensure_daily_stub"),
                patch.object(meet_ingest, "write_daily_journal", return_value={"ok": True}),
                patch.object(meet_ingest, "write_vault_native", return_value=fake_meeting) as write_native,
                patch.object(meet_ingest, "vault_root_path", return_value=Path(tmp)),
            ):
                result = meet_ingest.ingest_meet_recording(
                    vtt,
                    source_id=sid,
                    refresh_graphify=False,
                )
            self.assertTrue(result["ok"])
            self.assertEqual(result["transcript_source"], "vtt")
            write_native.assert_called_once()
            args, kwargs = write_native.call_args
            self.assertEqual(kwargs["template"], "meeting")
            self.assertIn("جلسه تست", kwargs["body"])


if __name__ == "__main__":
    unittest.main()
