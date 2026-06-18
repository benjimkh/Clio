#!/usr/bin/env python3
"""CLI — transcribe Farsi audio to stdout."""

from __future__ import annotations

import json
import sys

from src.integrations.transcribe_fa import TranscribeError, is_available, transcribe_fa


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        print("Usage: ./run.sh transcribe-fa <audio-file>", file=sys.stderr)
        return 1 if len(sys.argv) < 2 else 0

    if not is_available():
        print("Install STT deps: ./run.sh transcribe-install", file=sys.stderr)
        return 1

    path = sys.argv[1]
    as_json = "--json" in sys.argv[2:]
    try:
        result = transcribe_fa(path)
    except TranscribeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(result["text"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
