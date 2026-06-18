"""Feature wireframe PNG generation."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations.feature_wireframes import (
    build_feature_wireframes,
    extract_wireframe_screens,
    render_wireframe_png,
    wireframe_markdown_section,
)


class FeatureWireframeTests(unittest.TestCase):
    def test_extract_from_wireframe_section(self) -> None:
        baked = """
# Feature: Shorts

## Wireframe screens
- Screen 1: Home Shorts rail — entry from home
- Screen 2: Vertical player — swipe between clips

## Assumptions & gaps
"""
        screens = extract_wireframe_screens(baked, idea="shorts", title="Shorts")
        self.assertEqual(len(screens), 2)
        self.assertEqual(screens[0].title, "Home Shorts rail")

    def test_default_screens_for_shorts_idea(self) -> None:
        screens = extract_wireframe_screens("", idea="Shorts like Instagram reels", title="Shorts")
        self.assertGreaterEqual(len(screens), 3)
        layouts = {s.layout for s in screens}
        self.assertIn("vertical_player", layouts)

    def test_render_png_bytes(self) -> None:
        screens = extract_wireframe_screens("", idea="offline downloads", title="Offline")
        png = render_wireframe_png(screens[0])
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_markdown_section_uses_relative_paths(self) -> None:
        md = wireframe_markdown_section(
            [{"title": "Home", "api_url": "/api/wireframes/shorts-abc/01-home.png"}],
        )
        self.assertIn("![Home](/api/wireframes/shorts-abc/01-home.png)", md)

    @patch("src.integrations.feature_wireframes.preview_cache_dir")
    def test_consult_preview_writes_cache(self, mock_dir) -> None:
        import tempfile
        from pathlib import Path

        from src.integrations.feature_wireframes import build_consult_preview_wireframes

        with tempfile.TemporaryDirectory() as tmp:
            mock_dir.return_value = Path(tmp) / "bundle"
            baked = "## Wireframe screens\n- Screen 1: Home — entry\n\n## Assumptions & gaps\n"
            section, assets = build_consult_preview_wireframes(
                baked,
                idea="shorts",
                title="Shorts",
                slug="shorts",
            )
            self.assertIn("Wireframes (auto-generated)", section)
            self.assertGreaterEqual(len(assets), 1)
            self.assertTrue(assets[0]["api_url"].startswith("/api/wireframes/"))

    @patch("src.integrations.feature_wireframes.vault_root_path")
    def test_build_writes_assets_and_inserts_section(self, mock_root) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mock_root.return_value = Path(tmp)
            baked = "# Feature: Shorts\n\n## PRD\n\nBody\n\n## Assumptions & gaps\n"
            body, assets = build_feature_wireframes(
                baked,
                idea="vertical shorts feed",
                title="Shorts",
                slug="shorts",
            )
            self.assertGreaterEqual(len(assets), 1)
            self.assertIn("## Wireframes (auto-generated)", body)
            self.assertIn("## Assumptions & gaps", body)
            png_path = Path(tmp) / assets[0]["vault_path"]
            self.assertTrue(png_path.is_file())


if __name__ == "__main__":
    unittest.main()
