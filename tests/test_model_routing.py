"""PM model routing table."""

from __future__ import annotations

import unittest

from src.integrations.model_routing import route_spec, validate_route_model


class ModelRoutingTests(unittest.TestCase):
    def test_codebase_features_is_tier1(self) -> None:
        spec = route_spec("codebase_features")
        self.assertIsNotNone(spec)
        assert spec is not None
        self.assertEqual(spec.model, "0 LLM")

    def test_backend_analyze_expects_14b(self) -> None:
        warnings = validate_route_model("backend_repo_analyze", "qwen/qwen2.5-coder-7b")
        self.assertTrue(any("14B" in w for w in warnings))

    def test_consult_bake_warns_on_14b_misroute(self) -> None:
        warnings = validate_route_model("consult_feature_bake", "qwen/qwen2.5-coder-14b")
        self.assertTrue(any("9B" in w for w in warnings))


if __name__ == "__main__":
    unittest.main()
