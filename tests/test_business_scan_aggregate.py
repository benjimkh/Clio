"""Tests for scan-only business map aggregation."""

from __future__ import annotations

import unittest

from src.integrations.business_scan_aggregate import (
    build_deterministic_system_map,
    parse_scan_note,
)


SAMPLE_SCAN = """---
title: Backend scan
---

# Backend scan: neptune/subscriptions

- Branch: `develop`
- Commit: `abc123def456`

## Technology

- Go: 42 files
- YAML: 3 files

## Entrypoints

- `cmd/subscription/main.go`
- `internal/api/handler.go`

## Cross-repo references

- `scrat/scrat`
- `filmnet-vod/payment`

## Infrastructure signals

- `docker-compose.yml`: local stack
- `Dockerfile`: container build

## Deprecated / legacy signals

| Signal | Count |
| --- | --- |
| TODO deprecate | 2 |
"""


class BusinessScanAggregateTests(unittest.TestCase):
    def test_parse_scan_note(self) -> None:
        s = parse_scan_note("Codebase/neptune-subscriptions.md", SAMPLE_SCAN)
        self.assertEqual(s.repo_id, "neptune/subscriptions")
        self.assertEqual(s.branch, "develop")
        self.assertIn("Go", s.languages)
        self.assertEqual(len(s.entrypoints), 2)
        self.assertIn("scrat/scrat", s.cross_refs)

    def test_deterministic_map_includes_domains(self) -> None:
        s = parse_scan_note("Codebase/neptune-subscriptions.md", SAMPLE_SCAN)
        md = build_deterministic_system_map([s])
        self.assertIn("Subscription & entitlement", md)
        self.assertIn("neptune/subscriptions", md)


if __name__ == "__main__":
    unittest.main()
