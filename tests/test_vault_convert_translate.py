"""Vault convert translation — Iris PersianMind / TranslateGemma stack."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.dashboard.app import app
from src.integrations.lmstudio import LMStudioResult
from src.integrations.translate_locale import detect_translate_locale
from src.integrations.vault_convert_translate import (
    contains_persian,
    needs_english_translation,
    translate_document,
    translate_if_needed,
    validate_translation,
    _strip_model_fence,
)
from tests.fixtures.convert_docs import FARSI_MOBILE

HALLUCINATED = """Today, finally at Filmnet:

We have completed the development of the new analytics dashboard.
The dashboard provides real-time insights into user engagement and content performance.
Key features include:
Visitor demographics
Popular content analysis
Engagement metrics (views, likes, comments)
The backend is built using Node.js and MongoDB.
Frontend development was done with React.
Integration with KMP analytics tools is seamless.
FS-1234 ticket has been resolved."""

_IRIS_READY = {"ok": True, "autostart": False, "detail": "persianmind-v1.0 ready", "backend": "persianmind"}


def _lm(text: str, *, model: str = "test") -> LMStudioResult:
    return LMStudioResult(
        text=text,
        model=model,
        usage={"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
    )


class ConvertTranslateTests(unittest.TestCase):
    def test_contains_persian(self) -> None:
        self.assertTrue(contains_persian("معماری پلیر"))
        self.assertFalse(contains_persian("# Player architecture\n\nKMP layers."))

    def test_detect_farsi_locale(self) -> None:
        self.assertEqual(detect_translate_locale("امروز فیچر لایو"), "fa")

    def test_strip_fence(self) -> None:
        raw = "```markdown\n# Title\n\nBody\n```"
        self.assertEqual(_strip_model_fence(raw), "# Title\n\nBody")

    def test_needs_english_cyrillic(self) -> None:
        self.assertTrue(needs_english_translation("Архитектура плеера"))

    def test_validate_rejects_hallucination(self) -> None:
        source = "امروز با بالاخره فیچر لایو رو بردیم بالا"
        ok, reason = validate_translation(source, HALLUCINATED)
        self.assertFalse(ok)
        self.assertIn("longer", reason.lower())

    def test_validate_accepts_literal_short(self) -> None:
        source = "امروز فیچر لایو را بالا آوردیم"
        ok, _ = validate_translation(source, "Today we brought the live feature up.")
        self.assertTrue(ok)

    def test_no_english_no_llm(self) -> None:
        with patch("src.integrations.vault_convert_translate.run_lmstudio") as mock_llm:
            out = translate_if_needed("# English only\n\nHello.")
        mock_llm.assert_not_called()
        self.assertFalse(out["translated"])
        self.assertIn("English", out["text"])

    @patch(
        "src.integrations.vault_convert_translate.run_lmstudio",
        return_value=_lm("# Player architecture\n\nKMP player layers for Android and iOS."),
    )
    @patch("src.integrations.vault_convert_translate.ensure_translate_model", return_value=_IRIS_READY)
    def test_translate_farsi_fixture(self, _load: object, mock_llm: object) -> None:
        out = translate_if_needed(FARSI_MOBILE)
        self.assertTrue(out["translated"])
        self.assertIn("Player", out["text"])
        mock_llm.assert_called()
        self.assertEqual(mock_llm.call_args.kwargs.get("model"), "persianmind-v1.0")

    @patch(
        "src.integrations.vault_convert_translate.run_lmstudio",
        return_value=_lm("# Long doc\n\n" + ("paragraph. " * 400)),
    )
    @patch("src.integrations.vault_convert_translate.ensure_translate_model", return_value=_IRIS_READY)
    def test_translate_long_doc_uses_iris(self, _load: object, mock_llm: object) -> None:
        long_fa = "# معماری\n\n" + ("این یک پاراگراف فنی است. " * 400)
        translate_if_needed(long_fa)
        self.assertEqual(mock_llm.call_args.kwargs.get("model"), "persianmind-v1.0")

    @patch(
        "src.integrations.vault_convert_translate.run_lmstudio",
        return_value=_lm(HALLUCINATED),
    )
    @patch("src.integrations.vault_convert_translate.ensure_translate_model", return_value=_IRIS_READY)
    @patch(
        "src.integrations.vault_convert_translate.get_settings",
        return_value=type("S", (), {"clio_translate_trust_model": False, "iris_translate_enabled": True, "iris_translate_persianmind_id": "persianmind-v1.0", "lmstudio_model_14b": "qwen2.5-14b-instruct", "lmstudio_max_tokens": 4096, "lmstudio_translate_timeout": 120.0})(),
    )
    def test_translate_short_rejects_hallucination(self, _settings: object, _load: object, mock_llm: object) -> None:
        short = "امروز با بالاخره فیچر لایو رو بردیم بالا"
        out = translate_if_needed(short)
        self.assertTrue(out.get("translation_failed"))
        self.assertFalse(out["translated"])
        self.assertEqual(out["text"], short)

    @patch(
        "src.integrations.vault_convert_translate.run_lmstudio",
        return_value=_lm(HALLUCINATED),
    )
    @patch("src.integrations.vault_convert_translate.ensure_translate_model", return_value=_IRIS_READY)
    @patch(
        "src.integrations.vault_convert_translate.get_settings",
        return_value=type("S", (), {"clio_translate_trust_model": True, "iris_translate_enabled": True, "iris_translate_persianmind_id": "persianmind-v1.0", "lmstudio_model_14b": "qwen2.5-14b-instruct", "lmstudio_max_tokens": 4096, "lmstudio_translate_timeout": 120.0})(),
    )
    def test_translate_trust_model_accepts_first_output(self, _settings: object, _load: object, mock_llm: object) -> None:
        short = "امروز با بالاخره فیچر لایو رو بردیم بالا"
        out = translate_if_needed(short)
        self.assertTrue(out["translated"])
        self.assertEqual(out["text"], HALLUCINATED)
        self.assertEqual(mock_llm.call_count, 1)

    @patch(
        "src.integrations.vault_convert_translate.run_lmstudio",
        return_value=_lm("Today we finally brought the live feature up."),
    )
    @patch("src.integrations.vault_convert_translate.ensure_translate_model", return_value=_IRIS_READY)
    def test_translate_short_persian_uses_persianmind(self, _load: object, mock_llm: object) -> None:
        short = "امروز فیچر لایو را بالا آوردیم"
        out = translate_if_needed(short)
        self.assertTrue(out["translated"])
        self.assertEqual(mock_llm.call_args.kwargs.get("model"), "persianmind-v1.0")

    @patch(
        "src.dashboard.app.translate_document",
        return_value={
            "text": "# Player architecture\n\nTranslated.",
            "translated": True,
            "had_persian": True,
            "model": "persianmind-v1.0",
        },
    )
    def test_api_translate(self, _tr: object) -> None:
        client = TestClient(app)
        r = client.post("/api/vault/convert/translate", json={"raw": FARSI_MOBILE})
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertTrue(data["translated"])
        self.assertIn("Player", data["text"])


if __name__ == "__main__":
    unittest.main()
