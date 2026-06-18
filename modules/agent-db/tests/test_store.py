"""forge_agent_db unit tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from forge_agent_db import AgentStore


class AgentStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._db = Path(self._tmp.name) / "athena.db"
        self.store = AgentStore(self._db, agent_id="athena")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_glossary_and_memory(self) -> None:
        self.store.upsert_glossary(locale="en", phrase_src="sentry regression", title_en="Triage Sentry crash")
        self.store.upsert_memory(category="jira", phrase="FS hygiene", content="Link Sentry in description")
        hit = self.store.lookup_glossary("en", "check sentry regression on android")
        assert hit is not None
        self.assertIn("Triage", hit["title_en"])
        mem = self.store.lookup_memory("jira", "FS hygiene")
        assert mem is not None
        stats = self.store.stats()
        self.assertEqual(stats["glossary_total"], 1)
        self.assertEqual(stats["memory_total"], 1)

    def test_learn_from_approval(self) -> None:
        self.store.learn_from_approval(
            {"summary": "Triage FS-99 login bug", "description": "Investigate login crash on Android"},
            category="jira",
        )
        self.assertEqual(self.store.stats()["glossary_total"], 1)
        self.assertEqual(self.store.stats()["memory_total"], 1)


if __name__ == "__main__":
    unittest.main()
