"""Transcribe decode preset tests."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.transcribe_fa import transcribe_decode_options


class TranscribeDecodeTests(unittest.TestCase):
    @patch("src.integrations.transcribe_fa.get_settings")
    def test_high_quality_preset(self, mock_settings: object) -> None:
        mock_settings.return_value.clio_transcribe_quality = "high"
        opts = transcribe_decode_options()
        self.assertEqual(opts["beam_size"], 8)
        self.assertEqual(opts["patience"], 1.5)
        self.assertIn("vad_parameters", opts)

    @patch("src.integrations.transcribe_fa.get_settings")
    def test_balanced_preset(self, mock_settings: object) -> None:
        mock_settings.return_value.clio_transcribe_quality = "balanced"
        opts = transcribe_decode_options()
        self.assertEqual(opts["beam_size"], 5)


if __name__ == "__main__":
    unittest.main()
