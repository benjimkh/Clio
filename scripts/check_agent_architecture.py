#!/usr/bin/env python3
"""Run Forge architecture barricades for this project."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
FORGE = PROJECT.parent / "Forge"
CHECK = FORGE / "scripts" / "check_agent_architecture.py"


def main() -> int:
    if not CHECK.is_file():
        print(f"Forge checker not found: {CHECK}", file=sys.stderr)
        return 1
    cmd = [sys.executable, str(CHECK), str(PROJECT), *sys.argv[1:]]
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
