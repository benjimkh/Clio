#!/usr/bin/env python3
"""Poll Google Drive Meet Recordings folder and ingest new files (tier-1)."""

from __future__ import annotations

import argparse
import json
import sys

from src.integrations.google_meet_drive import GoogleMeetError, poll_and_ingest, status


def main() -> int:
    parser = argparse.ArgumentParser(description="Poll Meet Recordings on Drive")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--no-daily", action="store_true", help="Skip daily journal append")
    args = parser.parse_args()

    st = status()
    if not st.get("available"):
        print("Google API not installed — run ./run.sh meet-install", file=sys.stderr)
        return 1
    if not st.get("configured"):
        print("Set CLIO_GOOGLE_CLIENT_ID and CLIO_GOOGLE_CLIENT_SECRET in .env", file=sys.stderr)
        return 1
    if not st.get("connected"):
        print("Not connected — run ./run.sh meet-google-auth", file=sys.stderr)
        return 1

    try:
        result = poll_and_ingest(limit=args.limit, also_daily=not args.no_daily)
    except GoogleMeetError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
