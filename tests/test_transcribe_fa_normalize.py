"""Persian STT normalization rules."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.transcribe_fa_normalize import (
    extra_normalize_rules,
    normalize_transcribe_text,
    parse_extra_normalize_rules,
)


class TranscribeNormalizeTests(unittest.TestCase):
    def test_jomeh_to_jun_after_yazdah(self) -> None:
        raw = "امروز یازده جمع ما برای آیوس ریلیز دادیم"
        fixed = normalize_transcribe_text(raw)
        self.assertIn("یازده جون", fixed)
        self.assertNotIn("یازده جمع", fixed)

    def test_jom_to_jun(self) -> None:
        self.assertIn("پنج جون", normalize_transcribe_text("امروز پنج جم ریلیز"))

    def test_bist_yek_jomeh(self) -> None:
        self.assertIn("بیست و یک جون", normalize_transcribe_text("بیست و یک جمع"))

    def test_leaves_jomeh_friday(self) -> None:
        raw = "فردا جمعه جلسه داریم"
        self.assertEqual(normalize_transcribe_text(raw), raw)

    def test_may_mah_in_release_context(self) -> None:
        raw = "پانزده ماه برای ریلیز"
        self.assertIn("پانزده مه", normalize_transcribe_text(raw))

    def test_march_march_typo(self) -> None:
        self.assertIn("سوم مارس", normalize_transcribe_text("سوم مارچ"))

    def test_hotfix_spacing(self) -> None:
        self.assertIn("هاتفیکس", normalize_transcribe_text("هات فیکس دادیم"))

    def test_version_missing_dot(self) -> None:
        self.assertIn("1.14.2", normalize_transcribe_text("یک نقطه چهارده دو"))

    def test_version_heydood(self) -> None:
        self.assertIn("1.14.1", normalize_transcribe_text("ورژن یک هیوده یک"))

    def test_version_semver_phrase(self) -> None:
        self.assertEqual(
            normalize_transcribe_text("ورژن شد یک نقطه چهارده نقطه دو"),
            "ورژن شد 1.14.2",
        )

    def test_verzion_moon(self) -> None:
        self.assertIn("ورژن ما شد", normalize_transcribe_text("ورژن مون شد"))

    def test_app_tv_spacing(self) -> None:
        self.assertIn("اپ تیوی", normalize_transcribe_text("برای اپ تی وی"))

    def test_pronoun_ma_after_date_unchanged(self) -> None:
        raw = "امروز یازده جون ما برای iOS"
        self.assertIn("ما برای", normalize_transcribe_text(raw.replace("جون", "جمع")))

    def test_ordinal_suffix_before_june(self) -> None:
        self.assertIn("یازده جون", normalize_transcribe_text("یازدهم جمع"))

    def test_ios_ayous(self) -> None:
        self.assertIn("iOS", normalize_transcribe_text("برای آیوس"))

    def test_filmnet_spacing(self) -> None:
        self.assertIn("Filmnet", normalize_transcribe_text("تیم فیلم نت"))

    def test_version_w_connector(self) -> None:
        self.assertIn("1.14.2", normalize_transcribe_text("ورژن یک و چهارده و دو"))

    def test_october_shorthand(self) -> None:
        self.assertIn("پنج اکتبر", normalize_transcribe_text("پنج اکت"))

    def test_standup_spacing(self) -> None:
        self.assertIn("standup", normalize_transcribe_text("استند آپ امروز"))

    def test_kmp_persian(self) -> None:
        self.assertIn("KMP", normalize_transcribe_text("پروژه کی ام پی"))

    def test_parse_extra_rules(self) -> None:
        rules = parse_extra_normalize_rules("# comment\n\\bfoo\\b|bar\nbad[|nope")
        self.assertEqual(len(rules), 1)
        self.assertEqual(rules[0][0].sub("bar", "foo"), "bar")

    def test_extra_rules_from_env(self) -> None:
        extra_normalize_rules.cache_clear()
        with patch(
            "src.integrations.transcribe_fa_normalize.get_settings",
            return_value=type("S", (), {"clio_transcribe_normalize_extra": r"\bتست\b|test", "clio_transcribe_normalize_rules": ""})(),
        ):
            extra_normalize_rules.cache_clear()
            self.assertIn("test", normalize_transcribe_text("این تست است"))
        extra_normalize_rules.cache_clear()


if __name__ == "__main__":
    unittest.main()
