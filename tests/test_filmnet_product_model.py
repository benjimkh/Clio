"""Filmnet product model barricades for feature bake."""

from __future__ import annotations

import unittest

from src.integrations.filmnet_product_model import (
    enrich_feature_idea_for_synth,
    filmnet_consult_knowledge_block,
    filmnet_ux_baseline_snippet,
    ugc_drift_warning,
)


class FilmnetProductModelTests(unittest.TestCase):
    def test_baseline_mentions_filmnet_ir_and_camila(self) -> None:
        text = filmnet_ux_baseline_snippet()
        self.assertIn("filmnet.ir", text)
        self.assertIn("Camila", text)
        self.assertIn("does not", text.lower())
        self.assertIn("VOD journeys", text)

    def test_consult_block_includes_viewer_model_and_vod(self) -> None:
        text = filmnet_consult_knowledge_block()
        self.assertIn("Filmnet product model", text)
        self.assertIn("filmnet.ir", text)
        self.assertIn("Subscribe / rent", text)
        self.assertIn("Indra", text)

    def test_enrich_clarifies_youtube_as_viewer_reference(self) -> None:
        idea = "Shorts like YouTube with likes and comments"
        out = enrich_feature_idea_for_synth(idea)
        self.assertIn("viewer experience", out.lower())
        self.assertIn("filmnet.ir", out.lower())
        self.assertIn("missing today", out.lower())

    def test_ugc_drift_warning_on_create_language(self) -> None:
        baked = "## FR-1\nUsers can create and edit Shorts videos from the home screen."
        out = ugc_drift_warning("Shorts like Instagram reels", baked)
        self.assertTrue(out.startswith("> **Filmnet UX correction:**"))

    def test_no_warning_when_ugc_explicitly_requested(self) -> None:
        baked = "Users can upload creator videos"
        out = ugc_drift_warning("allow users to upload UGC shorts", baked)
        self.assertEqual(out, baked)


if __name__ == "__main__":
    unittest.main()
