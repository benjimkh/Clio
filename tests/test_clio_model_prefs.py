"""Tests for Clio model pin — panel Settings → Hermes profile `clio`."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from src.integrations import clio_model_prefs as prefs


class ClioModelPrefsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = Path(self._testMethodName + "_pin")
        self._tmpdir.mkdir(exist_ok=True)
        self._profile_dir = self._tmpdir / "profiles" / "clio"
        self._profile_dir.mkdir(parents=True)
        self._runtime_pin = self._tmpdir / "runtime" / "model_pin.json"

    def tearDown(self) -> None:
        import shutil

        if self._tmpdir.exists():
            shutil.rmtree(self._tmpdir, ignore_errors=True)

    def _patch_paths(self) -> None:
        prefs._PROFILES_DIR = self._tmpdir / "profiles"
        prefs._RUNTIME_PIN = self._runtime_pin

    def test_prefer_hermes_when_deepseek_pinned(self) -> None:
        self._patch_paths()
        (self._profile_dir / "config.yaml").write_text(
            yaml.safe_dump({"model": {"provider": "deepseek", "default": "deepseek-chat"}}),
            encoding="utf-8",
        )
        self.assertTrue(prefs.prefer_hermes_synth())
        self.assertEqual(prefs.synth_backend_hint(), "hermes")

    def test_no_hermes_when_lmstudio_pinned(self) -> None:
        self._patch_paths()
        (self._profile_dir / "config.yaml").write_text(
            yaml.safe_dump({"model": {"provider": "lmstudio", "default": "qwen"}}),
            encoding="utf-8",
        )
        self.assertFalse(prefs.prefer_hermes_synth())
        self.assertIsNone(prefs.synth_backend_hint())

    def test_runtime_pin_overrides_yaml(self) -> None:
        self._patch_paths()
        (self._profile_dir / "config.yaml").write_text(
            yaml.safe_dump({"model": {"provider": "lmstudio", "default": "qwen"}}),
            encoding="utf-8",
        )
        prefs.write_runtime_pin(provider="deepseek", model="deepseek-chat")
        pin = prefs.get_clio_model_pin()
        self.assertEqual(pin["provider"], "deepseek")
        self.assertEqual(pin["model"], "deepseek-chat")

    def test_model_pin_status_shape(self) -> None:
        self._patch_paths()
        prefs.write_runtime_pin(provider="anthropic", model="claude-sonnet-4")
        status = prefs.model_pin_status()
        self.assertEqual(status["profile"], "clio")
        self.assertTrue(status["prefer_hermes"])
        self.assertIn("config_path", status)


class ResolveBackendPinTests(unittest.TestCase):
    @patch("forge_hermes_bridge.hermes_profile_ready", return_value=True)
    @patch("src.integrations.clio_model_prefs.synth_backend_hint", return_value="hermes")
    def test_resolve_backend_uses_hermes_when_api_pinned(self, _hint, _ready) -> None:
        from src.integrations.query_synthesize import resolve_synthesize_backend

        self.assertEqual(resolve_synthesize_backend(), "hermes")

    @patch("forge_hermes_bridge.hermes_profile_ready", return_value=False)
    @patch("src.integrations.clio_model_prefs.synth_backend_hint", return_value="hermes")
    def test_resolve_backend_raises_when_hermes_not_ready(self, _hint, _ready) -> None:
        from src.integrations.query_synthesize import QuerySynthesizeError, resolve_synthesize_backend

        with self.assertRaises(QuerySynthesizeError):
            resolve_synthesize_backend()


if __name__ == "__main__":
    unittest.main()
