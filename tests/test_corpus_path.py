"""Corpus path for graphify."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.config import corpus_path, graphify_graph_path


class CorpusPathTests(unittest.TestCase):
    def test_vault_corpus_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = {"graphify_corpus": "vault", "vault_team_root": "Filmnet"}
            with patch("src.config.load_vault_map", return_value=cfg):
                with patch("src.config.vault_root_path", return_value=root):
                    self.assertEqual(corpus_path(), root)

    def test_filmnet_corpus_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = {"vault_team_root": "Filmnet"}
            with patch("src.config.load_vault_map", return_value=cfg):
                with patch("src.config.vault_root_path", return_value=root):
                    self.assertEqual(corpus_path(), root / "Filmnet")

    def test_graphify_prefers_vault_out_when_vault_corpus(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            graph = root / "graphify-out" / "graph.json"
            graph.parent.mkdir(parents=True)
            graph.write_text("{}", encoding="utf-8")
            cfg = {"graphify_corpus": "vault", "vault_team_root": "Filmnet"}
            with patch("src.config.load_vault_map", return_value=cfg):
                with patch("src.config.vault_root_path", return_value=root):
                    self.assertEqual(graphify_graph_path(), graph)


if __name__ == "__main__":
    unittest.main()
