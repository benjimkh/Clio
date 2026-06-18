"""Graphify chat formatting."""

from __future__ import annotations

import unittest

from src.integrations.graphify_query_result import format_graphify_chat_reply


class GraphifyChatFormatTests(unittest.TestCase):
    def test_formats_documents_not_raw_nodes(self) -> None:
        reply = format_graphify_chat_reply(
            {
                "headline": "Found 3 sections across 2 documents (BFS · depth 2)",
                "documents": [
                    {
                        "source_file": "Mobile/player/ARCHITECTURE.md",
                        "vault_path": "Filmnet/Mobile/player/ARCHITECTURE.md",
                        "sections": [
                            {"label": "Layering", "location": "L24"},
                            {"label": "Playback", "location": "L88"},
                        ],
                    },
                    {
                        "source_file": "Mobile/player/README.md",
                        "vault_path": "Filmnet/Mobile/player/README.md",
                        "sections": [{"label": "Overview", "location": "L1"}],
                    },
                ],
                "graph": {"edges": [{"from": "a", "to": "b"}]},
            }
        )
        self.assertIn("ARCHITECTURE.md", reply)
        self.assertIn("Layering", reply)
        self.assertIn("Filmnet/Mobile/player/ARCHITECTURE.md", reply)
        self.assertIn("Graph** tab", reply)
        self.assertNotIn("NODE ", reply)
        self.assertNotIn("EDGE ", reply)


if __name__ == "__main__":
    unittest.main()
