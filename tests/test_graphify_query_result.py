"""Graphify query parsing and enrichment."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.graphify_query_result import (
    enrich_query_result,
    parse_graphify_output,
    source_file_to_vault,
)

SAMPLE = """\
Traversal: BFS depth=2 | Start: ['Deep linking', 'DEEP_LINKING.md'] | 3 nodes found

NODE Deep linking — Filmnet KMP [src=Mobile/deeplinking/DEEP_LINKING.md loc=L14 community=2]
NODE Android [src=Mobile/deeplinking/DEEP_LINKING.md loc=L285 community=2]
NODE README.md [src=Mobile/deeplinking/README.md loc=L1 community=185]
"""


class GraphifyQueryResultTests(unittest.TestCase):
    def test_parse_traversal_and_nodes(self) -> None:
        parsed = parse_graphify_output(SAMPLE)
        self.assertEqual(parsed["summary"]["algorithm"], "BFS")
        self.assertEqual(parsed["summary"]["depth"], 2)
        self.assertEqual(parsed["summary"]["node_count"], 3)
        self.assertEqual(len(parsed["nodes"]), 3)
        self.assertEqual(parsed["nodes"][0]["label"], "Deep linking — Filmnet KMP")

    def test_source_file_to_vault_from_manifest(self) -> None:
        with patch(
            "src.integrations.graphify_query_result._vault_index",
            return_value={"Mobile/deeplinking/DEEP_LINKING.md": "Filmnet/Mobile/deeplinking/DEEP_LINKING.md"},
        ):
            vp = source_file_to_vault("Mobile/deeplinking/DEEP_LINKING.md")
        self.assertEqual(vp, "Filmnet/Mobile/deeplinking/DEEP_LINKING.md")

    def test_enrich_groups_documents(self) -> None:
        with patch("src.integrations.graphify_query_result._load_graph_index"):
            result = enrich_query_result(SAMPLE)
        self.assertIn("headline", result)
        self.assertEqual(len(result["documents"]), 2)
        deep = next(d for d in result["documents"] if d["source_file"].endswith("DEEP_LINKING.md"))
        self.assertEqual(len(deep["sections"]), 2)
        self.assertTrue(deep["vault_path"].startswith("Filmnet/"))


if __name__ == "__main__":
    unittest.main()
