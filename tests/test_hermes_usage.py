"""Hermes token delta tests."""

from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations import hermes_usage as hu


class HermesUsageTests(unittest.TestCase):
    def test_usage_delta(self) -> None:
        before = {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120}
        after = {"prompt_tokens": 250, "completion_tokens": 45, "total_tokens": 295}
        delta = hu.usage_delta(before, after)
        self.assertEqual(delta["prompt_tokens"], 150)
        self.assertEqual(delta["completion_tokens"], 25)
        self.assertEqual(delta["total_tokens"], 175)

    def test_snapshot_from_state_db(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "state.db"
            conn = sqlite3.connect(db)
            conn.execute(
                """
                CREATE TABLE sessions (
                    id TEXT PRIMARY KEY,
                    input_tokens INTEGER,
                    output_tokens INTEGER,
                    cache_read_tokens INTEGER,
                    cache_write_tokens INTEGER,
                    reasoning_tokens INTEGER,
                    model TEXT
                )
                """
            )
            conn.execute(
                """
                INSERT INTO sessions VALUES
                ('sess1', 10, 5, 1, 0, 0, 'anthropic/claude-sonnet-4')
                """
            )
            conn.commit()
            conn.close()
            with patch.object(hu, "_STATE_DB", db):
                snap = hu.snapshot_session_tokens("sess1")
                self.assertEqual(snap["total_tokens"], 16)
                self.assertEqual(hu.session_model("sess1"), "anthropic/claude-sonnet-4")

    def test_record_hermes_usage_writes_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with patch("src.integrations.cache_store.DATA_DIR", Path(tmp)):
                hu.record_hermes_usage(
                    agent="hermes",
                    route="dashboard",
                    session_id="s1",
                    usage={"total_tokens": 42, "prompt_tokens": 30, "completion_tokens": 12},
                    model="test-model",
                )
            audit_path = Path(tmp) / "audit" / "actions.jsonl"
            lines = audit_path.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), 1)
            row = json.loads(lines[0])
            self.assertEqual(row["event"], "hermes_usage")
            self.assertEqual(row["total_tokens"], 42)


if __name__ == "__main__":
    unittest.main()
