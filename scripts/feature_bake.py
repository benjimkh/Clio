#!/usr/bin/env python3
"""CLI feature bake."""

from __future__ import annotations

import argparse
import sys

from src.integrations.feature_bake import FeatureBakeError, bake_feature


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("idea", help="Raw feature idea text")
    parser.add_argument("--no-vault", action="store_true")
    parser.add_argument("--no-graphify", action="store_true")
    args = parser.parse_args()
    try:
        result = bake_feature(
            args.idea,
            write_vault=not args.no_vault,
            refresh_graphify=not args.no_graphify,
        )
    except FeatureBakeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(result["reply"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
