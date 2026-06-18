"""Token usage aggregation tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.token_usage import get_usage_summary


class TokenUsageTests(unittest.TestCase):
    def test_aggregates_lmstudio_usage(self) -> None:
        rows = [
            {
                "event": "lmstudio_usage",
                "ts": "2026-06-11T10:00:00+00:00",
                "agent": "synth",
                "route": "query_synth",
                "model": "qwen2.5-14b-instruct",
                "prompt_tokens": 100,
                "completion_tokens": 25,
                "total_tokens": 125,
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            audit_dir = Path(tmp) / "audit"
            audit_dir.mkdir()
            (audit_dir / "actions.jsonl").write_text(
                "\n".join(json.dumps(r) for r in rows),
                encoding="utf-8",
            )
            with patch("src.integrations.token_usage.DATA_DIR", Path(tmp)):
                summary = get_usage_summary()

        synth = next(a for a in summary["agents"] if a["id"] == "synth")
        self.assertEqual(synth["total_tokens"], 125)
        self.assertEqual(synth["calls"], 1)
        self.assertEqual(summary["models"][0]["total_tokens"], 125)

    def test_aggregates_hermes_usage(self) -> None:
        rows = [
            {
                "event": "hermes_usage",
                "ts": "2026-06-11T10:00:00+00:00",
                "agent": "hermes",
                "route": "dashboard",
                "model": "anthropic/claude-sonnet-4",
                "prompt_tokens": 800,
                "completion_tokens": 120,
                "total_tokens": 920,
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            audit_dir = Path(tmp) / "audit"
            audit_dir.mkdir()
            (audit_dir / "actions.jsonl").write_text(
                "\n".join(json.dumps(r) for r in rows),
                encoding="utf-8",
            )
            with patch("src.integrations.token_usage.DATA_DIR", Path(tmp)):
                summary = get_usage_summary()

        hermes = next(a for a in summary["agents"] if a["id"] == "hermes")
        self.assertEqual(hermes["total_tokens"], 920)
        self.assertEqual(hermes["calls"], 1)
        self.assertFalse(summary["models"][0]["local"])

    def test_aggregates_claude_usage(self) -> None:
        rows = [
            {
                "event": "claude_usage",
                "ts": "2026-06-11T10:00:00+00:00",
                "agent": "business",
                "route": "competitor_vault_claude",
                "model": "claude-sonnet-4-6",
                "prompt_tokens": 18000,
                "completion_tokens": 900,
                "total_tokens": 18900,
                "cost_usd": 0.42,
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            audit_dir = Path(tmp) / "audit"
            audit_dir.mkdir()
            (audit_dir / "actions.jsonl").write_text(
                "\n".join(json.dumps(r) for r in rows),
                encoding="utf-8",
            )
            with patch("src.integrations.token_usage.DATA_DIR", Path(tmp)):
                summary = get_usage_summary()

        claude = next(m for m in summary["models"] if m["id"] == "claude-sonnet-4-6")
        self.assertEqual(claude["total_tokens"], 18900)
        self.assertEqual(claude["calls"], 1)
        self.assertFalse(claude["local"])
        self.assertEqual(claude["label"], "Claude Sonnet")
        self.assertAlmostEqual(claude["cost_usd"], 0.42)

    def test_backend_analyze_buckets_to_14b(self) -> None:
        rows = [
            {
                "event": "lmstudio_usage",
                "ts": "2026-06-15T15:27:11+00:00",
                "agent": "business",
                "route": "backend_repo_analyze",
                "model": "qwen2.5-9b-instruct",
                "prompt_tokens": 2706,
                "completion_tokens": 251,
                "total_tokens": 2957,
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            audit_dir = Path(tmp) / "audit"
            audit_dir.mkdir()
            (audit_dir / "actions.jsonl").write_text(
                "\n".join(json.dumps(r) for r in rows),
                encoding="utf-8",
            )
            with patch("src.integrations.token_usage.DATA_DIR", Path(tmp)):
                summary = get_usage_summary()

        q14 = next(m for m in summary["models"] if m["label"] == "Qwen 14B")
        self.assertEqual(q14["total_tokens"], 2957)
        self.assertEqual(q14["calls"], 1)


if __name__ == "__main__":
    unittest.main()
