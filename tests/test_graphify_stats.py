"""Graph stats — cache-first, no full graph parse when counts cached."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.integrations import graphify_stats
from src.integrations.graphify_stats import get_graph_stats, persist_graph_counts_to_status


class GraphifyStatsTests(unittest.TestCase):
    def setUp(self) -> None:
        graphify_stats._CACHE.update({"mtime": 0.0, "stats": {}})

    @patch("src.integrations.graphify_stats.graphify_graph_path")
    @patch("src.integrations.graphify_stats.read_cache")
    def test_uses_status_cache_without_reading_graph(self, read_cache, graph_path) -> None:
        read_cache.return_value = {
            "status": "ok",
            "nodes": 2306,
            "edges": 2193,
            "communities": 42,
            "updated_at": "2026-06-10T08:07:46+00:00",
        }
        fake = Path("/tmp/graph.json")
        graph_path.return_value = fake

        with patch.object(Path, "is_file", return_value=True):
            with patch.object(Path, "stat") as stat:
                stat.return_value.st_mtime = 1.0
                with patch.object(Path, "read_text") as read_text:
                    stats = get_graph_stats()

        read_text.assert_not_called()
        self.assertEqual(stats["nodes"], 2306)
        self.assertEqual(stats["edges"], 2193)
        self.assertEqual(stats["communities"], 42)

    def test_persist_counts_writes_links_as_edges(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            graph = Path(tmp) / "graph.json"
            graph.write_text(
                json.dumps(
                    {
                        "nodes": [{"id": "a", "community": 1}, {"id": "b"}],
                        "links": [{"from": "a", "to": "b"}],
                    }
                ),
                encoding="utf-8",
            )
            written: dict = {}

            def _write(name: str, data: dict) -> None:
                if name == "graphify_status.json":
                    written.update(data)

            with patch("src.integrations.graphify_stats.graphify_graph_path", return_value=graph):
                with patch("src.integrations.graphify_stats.read_cache", return_value={"status": "ok"}):
                    with patch("src.integrations.graphify_stats.write_cache", side_effect=_write):
                        persist_graph_counts_to_status()

            self.assertEqual(written.get("nodes"), 2)
            self.assertEqual(written.get("edges"), 1)
            self.assertEqual(written.get("communities"), 1)


if __name__ == "__main__":
    unittest.main()
