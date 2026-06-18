"""Feature bake owner context."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.feature_owners import build_owners_context


SAMPLE_OWNERSHIP = """# Ownership

## Owner Routing

| Change Area | Primary Owner |
|---|---|
| Web frontend | Saman Maghsodian |
"""


class FeatureOwnersTests(unittest.TestCase):
    @patch("src.integrations.feature_owners.lookup_teams")
    @patch("src.integrations.feature_owners._load_body")
    def test_includes_owner_routing(self, mock_load, mock_lookup) -> None:
        mock_load.return_value = SAMPLE_OWNERSHIP
        mock_lookup.return_value = []
        ctx = build_owners_context("subscription payment discount")
        self.assertIn("Owner Routing", ctx)
        self.assertIn("Saman Maghsodian", ctx)

    @patch("src.integrations.feature_owners.lookup_teams")
    @patch("src.integrations.feature_owners._load_body")
    def test_team_lookup_from_idea(self, mock_load, mock_lookup) -> None:
        mock_load.return_value = SAMPLE_OWNERSHIP
        mock_lookup.return_value = [
            {"name": "Backend Team", "lead": "Masih Akbari", "ownership": ["APIs"]},
        ]
        ctx = build_owners_context("backend subscription API")
        self.assertIn("Backend Team", ctx)
        self.assertIn("Masih Akbari", ctx)


if __name__ == "__main__":
    unittest.main()
