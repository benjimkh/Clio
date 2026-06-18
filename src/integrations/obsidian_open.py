"""Open the local Obsidian vault from the dashboard (macOS)."""

from __future__ import annotations

import platform
import subprocess
import urllib.parse
from pathlib import Path
from typing import Any

from src.config import vault_root_path
from src.integrations.obsidian_bootstrap import bootstrap_obsidian_vault


def open_obsidian_vault(*, vault_path: Path | str | None = None) -> dict[str, Any]:
    """Bootstrap vault config if needed, then open in Obsidian (or Finder on macOS)."""
    root = Path(vault_path).expanduser() if vault_path else vault_root_path()
    if not root.is_dir():
        raise ValueError(f"Vault missing: {root}")

    try:
        bootstrap_obsidian_vault()
    except Exception:
        pass

    resolved = str(root.resolve())

    if platform.system() != "Darwin":
        return {
            "ok": True,
            "method": "path",
            "vault_path": resolved,
            "message": f"Open this folder in Obsidian: {resolved}",
        }

    encoded = urllib.parse.quote(resolved, safe="")
    obsidian_app = Path("/Applications/Obsidian.app")
    if obsidian_app.is_dir():
        try:
            subprocess.run(
                ["open", f"obsidian://open?path={encoded}"],
                check=True,
                capture_output=True,
                text=True,
            )
            return {"ok": True, "method": "obsidian-uri", "vault_path": resolved}
        except (subprocess.CalledProcessError, OSError):
            pass
        try:
            subprocess.run(
                ["open", "-a", "Obsidian", resolved],
                check=True,
                capture_output=True,
                text=True,
            )
            return {"ok": True, "method": "obsidian-app", "vault_path": resolved}
        except (subprocess.CalledProcessError, OSError):
            pass

    subprocess.run(["open", resolved], check=True, capture_output=True, text=True)
    return {
        "ok": True,
        "method": "finder",
        "vault_path": resolved,
        "message": "Opened in Finder — use Obsidian: Open folder as vault.",
    }
