"""Farsi STT — transcribe_fa integration."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from src.dashboard.app import app
from src.integrations.transcribe_fa import (
    ALLOWED_AUDIO_SUFFIXES,
    TranscribeError,
    transcribe_fa,
    validate_audio_path,
)
from src.integrations.transcribe_fa_normalize import normalize_transcribe_text


class TranscribeFaTests(unittest.TestCase):
    def test_validate_audio_rejects_unknown_suffix(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".txt") as tmp:
            with self.assertRaises(TranscribeError):
                validate_audio_path(tmp.name)

    def test_validate_audio_accepts_wav(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            path = validate_audio_path(tmp.name)
            self.assertEqual(path.suffix, ".wav")

    @patch("src.integrations.transcribe_fa.get_settings")
    @patch("src.integrations.transcribe_fa._get_model")
    def test_transcribe_fa_applies_normalize(self, mock_get: MagicMock, mock_settings: MagicMock) -> None:
        mock_settings.return_value = MagicMock(
            clio_transcribe_model="test-model",
            clio_transcribe_device="cpu",
            clio_transcribe_compute_type="int8_float32",
            clio_transcribe_quality="high",
            clio_transcribe_normalize=True,
            clio_transcribe_hotwords="",
            clio_transcribe_initial_prompt="",
        )
        seg = MagicMock(text="امروز یازده جمع ")
        info = MagicMock(language="fa", language_probability=0.98, duration=3.2)
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([seg], info)
        mock_get.return_value = mock_model

        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            out = transcribe_fa(tmp.name)

        self.assertIn("یازده جون", out["text"])
        self.assertEqual(out.get("raw_text"), "امروز یازده جمع")

    @patch("src.integrations.transcribe_fa.get_settings")
    @patch("src.integrations.transcribe_fa._get_model")
    def test_transcribe_skip_normalize(self, mock_get: MagicMock, mock_settings: MagicMock) -> None:
        mock_settings.return_value = MagicMock(
            clio_transcribe_model="test-model",
            clio_transcribe_device="cpu",
            clio_transcribe_compute_type="int8_float32",
            clio_transcribe_quality="high",
            clio_transcribe_normalize=False,
            clio_transcribe_hotwords="",
            clio_transcribe_initial_prompt="",
        )
        raw = "امروز یازده جمع"
        seg = MagicMock(text=raw)
        info = MagicMock(language="fa", language_probability=0.98, duration=3.2)
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([seg], info)
        mock_get.return_value = mock_model

        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            out = transcribe_fa(tmp.name)

        self.assertEqual(out["text"], raw)
        self.assertIsNone(out.get("raw_text"))

    @patch("src.integrations.transcribe_fa.get_settings")
    @patch("src.integrations.transcribe_fa._get_model")
    def test_transcribe_fa_joins_segments(self, mock_get: MagicMock, mock_settings: MagicMock) -> None:
        mock_settings.return_value = MagicMock(
            clio_transcribe_model="test-model",
            clio_transcribe_device="cpu",
            clio_transcribe_compute_type="int8_float32",
            clio_transcribe_quality="high",
            clio_transcribe_normalize=False,
            clio_transcribe_hotwords="",
            clio_transcribe_initial_prompt="",
        )
        seg1 = MagicMock(text="سلام ")
        seg2 = MagicMock(text="دنیا")
        info = MagicMock(language="fa", language_probability=0.98, duration=3.2)
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([seg1, seg2], info)
        mock_get.return_value = mock_model

        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            out = transcribe_fa(tmp.name, source_name="memo.m4a")

        self.assertEqual(out["text"], "سلام دنیا")
        self.assertEqual(out["source_filename"], "memo.m4a")
        self.assertAlmostEqual(out["duration_sec"], 3.2)

    @patch("src.integrations.transcribe_fa._get_model")
    def test_transcribe_fa_empty_speech(self, mock_get: MagicMock) -> None:
        info = MagicMock(language="fa", language_probability=0.5, duration=1.0)
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([], info)
        mock_get.return_value = mock_model

        with tempfile.NamedTemporaryFile(suffix=".mp3") as tmp:
            with self.assertRaises(TranscribeError):
                transcribe_fa(tmp.name)


class TranscribeApiTests(unittest.TestCase):
    @patch("src.dashboard.app.transcribe_is_available", return_value=False)
    def test_api_transcribe_missing_deps(self, _avail: MagicMock) -> None:
        client = TestClient(app)
        resp = client.post(
            "/api/vault/convert/transcribe",
            files={"file": ("memo.wav", b"data", "audio/wav")},
        )
        self.assertEqual(resp.status_code, 503)

    @patch("src.dashboard.app.transcribe_fa")
    @patch("src.dashboard.app.transcribe_is_available", return_value=True)
    def test_api_transcribe_ok(self, _avail: MagicMock, mock_transcribe: MagicMock) -> None:
        mock_transcribe.return_value = {
            "text": "سلام",
            "model": "test-model",
            "duration_sec": 4.0,
            "language": "fa",
            "language_probability": 0.99,
            "source_filename": "memo.wav",
        }
        client = TestClient(app)
        resp = client.post(
            "/api/vault/convert/transcribe",
            files={"file": ("memo.wav", b"data", "audio/wav")},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["text"], "سلام")

    @patch("src.dashboard.app.transcribe_is_available", return_value=True)
    def test_api_transcribe_rejects_bad_suffix(self, _avail: MagicMock) -> None:
        client = TestClient(app)
        resp = client.post(
            "/api/vault/convert/transcribe",
            files={"file": ("memo.txt", b"data", "text/plain")},
        )
        self.assertEqual(resp.status_code, 400)


class TranscribeConstantsTests(unittest.TestCase):
    def test_allowed_suffixes_include_common_audio(self) -> None:
        for ext in (".wav", ".m4a", ".mp3", ".ogg"):
            self.assertIn(ext, ALLOWED_AUDIO_SUFFIXES)

    def test_model_not_loaded_initially(self) -> None:
        import src.integrations.transcribe_fa as mod

        mod._model = None
        mod._model_key = None
        self.assertFalse(mod.model_is_loaded())


if __name__ == "__main__":
    unittest.main()
