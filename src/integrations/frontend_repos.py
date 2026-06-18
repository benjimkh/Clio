"""Frontend repo registry — clone manifest and paths (tier-1)."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from src.config import CONFIG_DIR, PROJECT_ROOT, cache_path
from src.integrations.cache_store import read_cache, utc_now, write_cache

MANIFEST_NAME = "frontend_repos_manifest.json"


@dataclass(frozen=True)
class FrontendRepo:
    group: str
    name: str
    branch: str = ""
    local_path_override: str = ""

    @property
    def id(self) -> str:
        return f"{self.group}/{self.name}"

    def scan_branch(self) -> str:
        return self.branch or default_branch()

    @property
    def clone_url(self) -> str:
        cfg = load_frontend_config()
        host = cfg.get("git_host") or "git.scratnet.com"
        return f"git@{host}:{self.group}/{self.name}.git"

    @property
    def https_url(self) -> str:
        cfg = load_frontend_config()
        host = cfg.get("git_host") or "git.scratnet.com"
        return f"https://{host}/{self.group}/{self.name}"

    def local_path(self, root: Path | None = None) -> Path:
        if self.local_path_override:
            return Path(self.local_path_override).expanduser().resolve()
        base = root or frontend_root()
        return base / self.group / self.name

    def vault_slug(self) -> str:
        safe = self.name.replace(".", "-")
        return f"{self.group}-{safe}"


def load_frontend_config() -> dict[str, Any]:
    path = CONFIG_DIR / "frontend_repos.yaml"
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def frontend_root() -> Path:
    cfg = load_frontend_config()
    raw = cfg.get("root") or str(PROJECT_ROOT.parent.parent / "frontend")
    p = Path(str(raw)).expanduser()
    if not p.is_absolute():
        p = (PROJECT_ROOT / p).resolve()
    return p


def default_branch() -> str:
    return str(load_frontend_config().get("default_branch") or "develop")


def list_frontend_repos() -> list[FrontendRepo]:
    cfg = load_frontend_config()
    rows = cfg.get("repos") or []
    out: list[FrontendRepo] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        group = str(row.get("group") or "").strip()
        name = str(row.get("name") or "").strip()
        branch = str(row.get("branch") or "").strip()
        local_path = str(row.get("local_path") or "").strip()
        if group and name:
            out.append(
                FrontendRepo(
                    group=group,
                    name=name,
                    branch=branch,
                    local_path_override=local_path,
                )
            )
    return out


def _git_head(repo_path: Path) -> dict[str, str]:
    if not (repo_path / ".git").is_dir():
        return {}
    try:
        branch = subprocess.check_output(
            ["git", "-C", str(repo_path), "rev-parse", "--abbrev-ref", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        sha = subprocess.check_output(
            ["git", "-C", str(repo_path), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        return {"branch": branch, "commit_sha": sha}
    except (subprocess.CalledProcessError, OSError):
        return {}


def ensure_repo_branch(repo: FrontendRepo, *, branch: str | None = None) -> dict[str, Any]:
    target = branch or repo.scan_branch()
    dest = repo.local_path()
    entry: dict[str, Any] = {
        "id": repo.id,
        "expected_branch": target,
        "local_path": str(dest),
        "status": "missing",
        "error": "",
    }
    if not dest.is_dir() or not (dest / ".git").is_dir():
        entry["error"] = "not cloned — run ./run.sh frontend-clone"
        return entry

    try:
        subprocess.run(
            ["git", "-C", str(dest), "fetch", "--all", "--prune"],
            check=True,
            capture_output=True,
            text=True,
        )
        checkout = subprocess.run(
            ["git", "-C", str(dest), "checkout", target],
            capture_output=True,
            text=True,
        )
        if checkout.returncode != 0:
            entry["status"] = "branch_missing"
            entry["error"] = (checkout.stderr or checkout.stdout or f"branch {target} not found")[:500]
            entry.update(_git_head(dest))
            return entry
        subprocess.run(
            ["git", "-C", str(dest), "pull", "--ff-only", "origin", target],
            check=False,
            capture_output=True,
            text=True,
        )
        head = _git_head(dest)
        entry.update(head)
        entry["branch"] = head.get("branch") or target
        if entry["branch"] != target:
            entry["status"] = "wrong_branch"
            entry["error"] = f"HEAD is {entry['branch']}, expected {target}"
        else:
            entry["status"] = "ready"
    except subprocess.CalledProcessError as exc:
        entry["status"] = "checkout_failed"
        entry["error"] = (exc.stderr or exc.stdout or str(exc))[:500]
    return entry


def clone_or_pull_repo(repo: FrontendRepo, *, branch: str | None = None) -> dict[str, Any]:
    if repo.local_path_override:
        dest = repo.local_path()
        entry: dict[str, Any] = {
            "id": repo.id,
            "url": repo.https_url,
            "local_path": str(dest),
            "branch": branch or repo.scan_branch(),
            "status": "unknown",
            "error": "",
        }
        if dest.is_dir() and (dest / ".git").is_dir():
            try:
                subprocess.run(
                    ["git", "-C", str(dest), "fetch", "--all", "--prune"],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                subprocess.run(
                    ["git", "-C", str(dest), "pull", "--ff-only"],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                entry["status"] = "updated"
            except subprocess.CalledProcessError as exc:
                entry["status"] = "local"
                entry["error"] = (exc.stderr or exc.stdout or str(exc))[:200]
        else:
            entry["status"] = "missing"
            entry["error"] = f"override path not a git repo: {dest}"
        entry.update(_git_head(dest))
        entry["updated_at"] = utc_now()
        return entry

    root = frontend_root()
    root.mkdir(parents=True, exist_ok=True)
    dest = repo.local_path(root)
    target_branch = branch or repo.scan_branch()
    entry = {
        "id": repo.id,
        "url": repo.https_url,
        "local_path": str(dest),
        "branch": target_branch,
        "status": "unknown",
        "error": "",
    }

    if dest.is_dir() and (dest / ".git").is_dir():
        try:
            subprocess.run(
                ["git", "-C", str(dest), "fetch", "--all", "--prune"],
                check=True,
                capture_output=True,
                text=True,
            )
            subprocess.run(
                ["git", "-C", str(dest), "checkout", target_branch],
                check=False,
                capture_output=True,
                text=True,
            )
            subprocess.run(
                ["git", "-C", str(dest), "pull", "--ff-only"],
                check=True,
                capture_output=True,
                text=True,
            )
            entry["status"] = "updated"
        except subprocess.CalledProcessError as exc:
            entry["status"] = "pull_failed"
            entry["error"] = (exc.stderr or exc.stdout or str(exc))[:500]
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            subprocess.run(
                ["git", "clone", "--branch", target_branch, repo.clone_url, str(dest)],
                check=True,
                capture_output=True,
                text=True,
            )
            entry["status"] = "cloned"
        except subprocess.CalledProcessError:
            try:
                subprocess.run(
                    ["git", "clone", repo.clone_url, str(dest)],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                subprocess.run(
                    ["git", "-C", str(dest), "checkout", target_branch],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                entry["status"] = "cloned"
            except subprocess.CalledProcessError as exc2:
                entry["status"] = "clone_failed"
                entry["error"] = (exc2.stderr or exc2.stdout or str(exc2))[:500]

    entry.update(_git_head(dest))
    entry["updated_at"] = utc_now()
    return entry


def clone_all_frontend_repos(*, branch: str | None = None) -> dict[str, Any]:
    repos = list_frontend_repos()
    entries: list[dict[str, Any]] = []
    ok = 0
    for repo in repos:
        row = clone_or_pull_repo(repo, branch=repo.scan_branch())
        entries.append(row)
        if row.get("status") in {"cloned", "updated", "local"} and row.get("commit_sha"):
            ok += 1
    manifest = {
        "root": str(frontend_root()),
        "default_branch": branch or default_branch(),
        "repo_count": len(repos),
        "ok_count": ok,
        "repos": entries,
    }
    write_cache(MANIFEST_NAME, manifest)
    return manifest


def read_manifest() -> dict[str, Any]:
    return read_cache(MANIFEST_NAME)


def manifest_repo(repo: FrontendRepo) -> dict[str, Any] | None:
    manifest = read_manifest()
    for row in manifest.get("repos") or []:
        if row.get("id") == repo.id:
            return row
    return None
