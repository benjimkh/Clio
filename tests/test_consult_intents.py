"""Business consultant intent detection."""

from __future__ import annotations

import unittest

from src.integrations.consult_intents import (
    is_consult_intent,
    is_consult_prefix,
    parse_consult_question,
)


class ConsultIntentTests(unittest.TestCase):
    def test_parse_prefix(self) -> None:
        q, explicit = parse_consult_question("consult: prioritize mobile vs TV")
        self.assertTrue(explicit)
        self.assertEqual(q, "prioritize mobile vs TV")

    def test_prefix_detection(self) -> None:
        self.assertTrue(is_consult_prefix("consult"))
        self.assertTrue(is_consult_prefix("/consult: roadmap for 2026"))
        self.assertFalse(is_consult_prefix("what is our strategy"))

    def test_strategic_auto_detect(self) -> None:
        self.assertTrue(is_consult_intent("what should we prioritize for the mobile roadmap"))
        self.assertTrue(is_consult_intent("recommend next steps for go-to-market"))

    def test_factual_not_consult(self) -> None:
        self.assertFalse(is_consult_intent("who is farzan"))
        self.assertFalse(is_consult_intent("sync status"))


if __name__ == "__main__":
    unittest.main()
