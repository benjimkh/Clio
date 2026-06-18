"""Deprecation detection tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.integrations.backend_deprecation import (
    build_cross_repo_relations,
    extract_deprecation_signals,
)
from src.integrations.backend_repos import BackendRepo, default_branch


class BackendDeprecationTests(unittest.TestCase):
    def test_default_branch_is_develop(self) -> None:
        self.assertEqual(default_branch(), "develop")

    def test_detects_csharp_obsolete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "LegacyPayment.cs").write_text(
                '[Obsolete("Use PaymentV2 instead")]\npublic class OldPayment {}\n',
                encoding="utf-8",
            )
            repo = BackendRepo(group="filmnet-vod", name="payment")
            signals = extract_deprecation_signals(repo, root, list(root.rglob("*")))
            kinds = {s.kind for s in signals}
            self.assertIn("csharp_obsolete", kinds)
            self.assertTrue(any("PaymentV2" in (s.replacement_hint or "") for s in signals))

    def test_legacy_path_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root / "legacy" / "handlers"
            legacy.mkdir(parents=True)
            (legacy / "OldHandler.cs").write_text("// deprecated service\n", encoding="utf-8")
            repo = BackendRepo(group="neptune", name="subscriptions")
            signals = extract_deprecation_signals(repo, root, list(root.rglob("*")))
            self.assertTrue(any(s.kind == "legacy_path" for s in signals))

    def test_cross_repo_relations(self) -> None:
        from src.integrations.backend_deprecation import DeprecationSignal

        a = DeprecationSignal(
            repo_id="scrat/scrat",
            kind="csharp_obsolete",
            symbol="OldApi",
            file_path="a.cs",
            line=1,
            excerpt="",
            replacement_hint="PaymentV2",
        )
        b = DeprecationSignal(
            repo_id="filmnet-vod/payment",
            kind="csharp_obsolete",
            symbol="Legacy",
            file_path="b.cs",
            line=2,
            excerpt="",
            replacement_hint="PaymentV2",
        )
        rels = build_cross_repo_relations([a, b])
        self.assertTrue(any(r.get("type") == "shared_replacement" for r in rels))


if __name__ == "__main__":
    unittest.main()
