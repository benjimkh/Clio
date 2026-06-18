"""Product KB tier-1 queries — admin ownership, Anouk/Anil."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.product_kb_query import (
    classify_product_kb_query,
    is_product_kb_query,
    try_product_kb_result,
)


class ProductKbQueryTests(unittest.TestCase):
    def test_admin_ownership_question(self) -> None:
        self.assertEqual(
            classify_product_kb_query("how ownership is handled in admin panels?"),
            "admin_ownership",
        )
        self.assertTrue(is_product_kb_query("how ownership is handled in admin panels?"))

    def test_anouk_anil_rules(self) -> None:
        self.assertEqual(
            classify_product_kb_query(
                "give me more details on the rules defined in anouk and anil"
            ),
            "anouk_anil",
        )

    def test_detail_followup_uses_history(self) -> None:
        history = [
            {"role": "user", "content": "how ownership is handled in admin panels?"},
            {
                "role": "assistant",
                "content": "**Admin ownership & approval** — from Filmnet KB:\n\n### Owner Routing",
            },
        ]
        self.assertEqual(classify_product_kb_query("gimme more details", history=history), "admin_ownership")

    @patch("src.integrations.product_kb_query._load_body")
    def test_tier1_answer_from_vault(self, mock_load) -> None:
        mock_load.return_value = """# Ownership And Approval

## Owner Routing

| Change Area | Primary Owner |
|---|---|
| Web frontend | Saman Maghsodian |
"""
        result = try_product_kb_result("how ownership is handled in admin panels?")
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.get("query_route"), "product_kb")
        self.assertIn("Saman Maghsodian", result.get("tier1_answer") or "")


if __name__ == "__main__":
    unittest.main()
