#!/usr/bin/env python3
"""Validate Clio against architecture barricades."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

FORGE_ROOT = CLIO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = CLIO_ROOT / "config" / "architecture-barricades.yaml"
REGISTRY = CLIO_ROOT / "config" / "registry.yaml"


class CheckResult:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def fail(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    @property
    def ok(self) -> bool:
        return not self.errors


def _load_manifest() -> dict:
    if yaml is None:
        raise SystemExit("PyYAML required: pip install pyyaml")
    if not MANIFEST.is_file():
        raise SystemExit(f"Missing manifest: {MANIFEST}")
    data = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def _detect_slug(project: Path) -> str | None:
    knowledge = project / "knowledge"
    if not knowledge.is_dir():
        return None
    for child in sorted(knowledge.iterdir()):
        if child.is_dir() and child.name not in {"greeter", "orchestrator", "diagnostic", "prompts"}:
            if (child / "soul.md").is_file():
                return child.name
    return None


def _registry_entry(project: Path) -> dict | None:
    if not REGISTRY.is_file() or yaml is None:
        return None
    reg = yaml.safe_load(REGISTRY.read_text(encoding="utf-8")) or {}
    project_resolved = project.resolve()
    for agent in reg.get("agents") or []:
        path = agent.get("path") or ""
        candidate = (CLIO_ROOT / path).resolve()
        if candidate == project_resolved:
            return agent
    return None


def _expand(path_tpl: str, slug: str) -> str:
    return path_tpl.replace("{slug}", slug)


def _grep_paths(project: Path, glob: str) -> list[Path]:
    if "**" in glob:
        prefix, rest = glob.split("**", 1)
        prefix = prefix.rstrip("/")
        suffix = rest.lstrip("/")
        base = project / prefix if prefix else project
        if not base.exists():
            return []
        out: list[Path] = []
        for p in base.rglob(suffix or "*"):
            if p.is_file():
                out.append(p)
        return out
    p = project / glob
    return [p] if p.is_file() else []


def _check_dashboard_ui(
    project: Path,
    manifest: dict,
    result: CheckResult,
    *,
    scaffold: bool,
) -> None:
    """B12 — enforce docs/DASHBOARD_UI.md structure when dashboard static files exist."""
    ui = manifest.get("dashboard_ui")
    if not isinstance(ui, dict):
        return

    index = project / "src" / "dashboard" / "static" / "index.html"
    if not index.is_file():
        return

    def _fail(msg: str) -> None:
        if scaffold:
            result.warn(f"[scaffold] {msg}")
        else:
            result.fail(msg)

    html = index.read_text(encoding="utf-8")
    for needle in ui.get("index_html") or []:
        if needle not in html:
            _fail(f"B12 Dashboard UI: index.html missing {needle} — see docs/DASHBOARD_UI.md")
    for needle in ui.get("index_html_any") or []:
        if needle not in html:
            _fail(f"B12 Dashboard UI: index.html missing tab {needle}")

    forbidden = ui.get("forbidden_overview") or []
    if "pulse-deck" not in html:
        for bad in forbidden:
            if bad in html:
                _fail(f"B12 Dashboard UI: Overview must use pulse-deck + overview-cards — not {bad}")

    app_js = project / "src" / "dashboard" / "static" / "app.js"
    if app_js.is_file():
        js = app_js.read_text(encoding="utf-8")
        for needle in ui.get("app_js") or []:
            if needle not in js:
                _fail(f"B12 Dashboard UI: app.js missing {needle}")
        any_js = ui.get("app_js_any") or []
        if any_js and not any(n in js for n in any_js):
            _fail(f"B12 Dashboard UI: app.js must render pulse deck ({' or '.join(any_js)})")
        chat_any = ui.get("app_js_chat_any") or []
        if chat_any and not any(n in js for n in chat_any):
            _fail(f"B12 Dashboard UI: chat must show agent/route ({' or '.join(chat_any)})")
    else:
        _fail("B12 Dashboard UI: missing src/dashboard/static/app.js")

    app_py = project / "src" / "dashboard" / "app.py"
    if app_py.is_file():
        py = app_py.read_text(encoding="utf-8")
        for needle in ui.get("app_py") or []:
            if needle not in py:
                _fail(f"B12 Dashboard UI: app.py missing {needle}")
        any_py = ui.get("app_py_any") or []
        if any_py and not any(n in py for n in any_py):
            _fail(f"B12 Dashboard UI: app.py must expose agents API ({' or '.join(any_py)})")
    else:
        _fail("B12 Dashboard UI: missing src/dashboard/app.py")

    for rel in ui.get("required_file") or []:
        if not (project / rel).is_file():
            _fail(f"B12 Dashboard UI: missing {rel}")

    _check_dashboard_kanban(project, manifest, result, scaffold=scaffold, html=html)


def _check_pipeline_kanban(
    project: Path,
    manifest: dict,
    result: CheckResult,
    *,
    reg: dict | None,
    scaffold: bool,
    html: str,
) -> None:
    """B13 — internal pipeline kanban; no manual create."""
    pk = manifest.get("pipeline_kanban")
    if not isinstance(pk, dict) or not reg:
        return

    apply = False
    for key in (pk.get("registry_any_key"), pk.get("registry_any_key_alt")):
        if key and reg.get(key):
            apply = True
            break
    if not apply:
        return

    def _fail(msg: str) -> None:
        if scaffold:
            result.warn(f"[scaffold] {msg}")
        else:
            result.fail(msg)

    for rel in pk.get("required_files") or []:
        if not (project / rel).is_file():
            _fail(f"B13 Pipeline kanban: missing {rel}")

    req = project / "requirements.txt"
    if req.is_file():
        text = req.read_text(encoding="utf-8")
        for sub in pk.get("required_requirements_substrings") or []:
            if sub not in text:
                _fail(f"B13 Pipeline kanban: requirements.txt missing {sub}")

    chat_py = project / "src" / "integrations" / "kanban_chat.py"
    if chat_py.is_file():
        chat = chat_py.read_text(encoding="utf-8")
        for needle in pk.get("kanban_chat_required") or []:
            if needle not in chat:
                _fail(f"B13 Pipeline kanban: kanban_chat.py must include {needle!r}")
        for bad in pk.get("kanban_chat_forbidden") or []:
            if bad in chat:
                _fail(f"B13 Pipeline kanban: kanban_chat.py must not call {bad}")

    app_py = project / "src" / "dashboard" / "app.py"
    if app_py.is_file():
        py = app_py.read_text(encoding="utf-8")
        for bad in pk.get("app_py_forbidden") or []:
            if bad in py:
                _fail(f"B13 Pipeline kanban: app.py forbidden {bad}")

    if 'data-tab="kanban"' in html:
        for bad in pk.get("index_html_forbidden_when_kanban") or []:
            if bad in html:
                _fail(f"B13 Pipeline kanban: index.html must not have {bad}")


def _check_dashboard_kanban(
    project: Path,
    manifest: dict,
    result: CheckResult,
    *,
    scaffold: bool,
    html: str,
) -> None:
    """B12b — kanban tab must poll + fingerprint; bootstrap must include kanban."""
    kb = manifest.get("dashboard_ui_kanban")
    if not isinstance(kb, dict):
        return

    trigger = str(kb.get("trigger") or 'data-tab="kanban"')
    if trigger not in html:
        return

    def _fail(msg: str) -> None:
        if scaffold:
            result.warn(f"[scaffold] {msg}")
        else:
            result.fail(msg)

    app_js = project / "src" / "dashboard" / "static" / "app.js"
    if not app_js.is_file():
        _fail("B12 Kanban live sync: missing src/dashboard/static/app.js")
        return
    js = app_js.read_text(encoding="utf-8")
    for needle in kb.get("app_js") or []:
        if needle not in js:
            _fail(f"B12 Kanban live sync: app.js missing {needle} — see docs/DASHBOARD_UI.md § Kanban")

    app_py = project / "src" / "dashboard" / "app.py"
    if not app_py.is_file():
        _fail("B12 Kanban live sync: missing src/dashboard/app.py")
        return
    py = app_py.read_text(encoding="utf-8")
    for needle in kb.get("app_py") or []:
        if needle not in py:
            _fail(f"B12 Kanban live sync: app.py bootstrap must include {needle}")


def check_project(project: Path, *, scaffold: bool = False) -> CheckResult:
    result = CheckResult()
    project = project.resolve()
    if not project.is_dir():
        result.fail(f"Not a directory: {project}")
        return result

    manifest = _load_manifest()
    slug = _detect_slug(project)
    if not slug:
        result.fail("Cannot detect project slug — need knowledge/<slug>/soul.md")
        return result

    reg = _registry_entry(project)
    label = f"{project.name} ({slug})"
    print(f"\n{label}")
    print("-" * len(label))

    # Required files
    for rel in manifest.get("required_files") or []:
        rel_exp = _expand(rel, slug)
        path = project / rel_exp
        if scaffold and rel_exp in (manifest.get("scaffold_optional") or []):
            if not path.is_file():
                result.warn(f"[scaffold] optional missing: {rel_exp}")
            continue
        if not path.is_file():
            result.fail(f"Missing required file: {rel_exp}")

    # Greeter profile (path relative to project → Forge sibling)
    greeter_tpl = manifest.get("greeter_profile_glob") or ""
    greeter_path = project / _expand(greeter_tpl, slug)
    if not greeter_path.is_file():
        result.fail(f"Missing greeter module profile: {greeter_path.relative_to(project.parent.parent) if greeter_path.is_relative_to(project.parent.parent) else greeter_path}")

    # requirements.txt modules
    req = project / "requirements.txt"
    if req.is_file():
        text = req.read_text(encoding="utf-8")
        for sub in manifest.get("required_requirements_substrings") or []:
            if sub not in text:
                result.fail(f"requirements.txt missing: {sub}")
    else:
        result.fail("Missing requirements.txt")

    # AGENTS.md phrases
    agents_md = project / "AGENTS.md"
    if agents_md.is_file():
        body = agents_md.read_text(encoding="utf-8").lower()
        any_phrases = [p.lower() for p in (manifest.get("agents_md_any_phrases") or [])]
        if any_phrases and not any(p in body for p in any_phrases):
            result.fail("AGENTS.md must document one-profile + inner pipeline (B1)")
        for phrase in [p.lower() for p in (manifest.get("agents_md_slim_phrases") or [])]:
            if phrase not in body:
                result.fail(f"AGENTS.md missing Hermes slim policy: {phrase} (B11)")

    # agents.md table
    agents_doc = project / "knowledge" / slug / "docs" / "agents.md"
    if agents_doc.is_file():
        doc_body = agents_doc.read_text(encoding="utf-8")
        for phrase in manifest.get("agents_table_phrases") or []:
            if phrase not in doc_body:
                result.fail(f"knowledge/{slug}/docs/agents.md missing layer marker: {phrase}")

    # Cursor rule
    mdc = project / ".cursor" / "rules" / f"{slug}.mdc"
    if mdc.is_file():
        mdc_body = mdc.read_text(encoding="utf-8")
        for phrase in manifest.get("cursor_rule_phrases") or []:
            if phrase not in mdc_body:
                result.fail(f".cursor/rules/{slug}.mdc missing: {phrase}")
    else:
        result.fail(f"Missing .cursor/rules/{slug}.mdc")

    # B12 — Dashboard UI (when static dashboard exists)
    _check_dashboard_ui(project, manifest, result, scaffold=scaffold)
    index_html = project / "src" / "dashboard" / "static" / "index.html"
    html = index_html.read_text(encoding="utf-8") if index_html.is_file() else ""
    _check_pipeline_kanban(project, manifest, result, reg=reg, scaffold=scaffold, html=html)

    # Forbidden grep (tier-1 LLM)
    if not scaffold:
        for rule in manifest.get("forbidden_grep") or []:
            glob_pat = rule.get("path_glob") or ""
            pattern = rule.get("pattern") or ""
            msg = rule.get("message") or "Forbidden pattern"
            try:
                rx = re.compile(pattern, re.I)
            except re.error:
                continue
            for fp in _grep_paths(project, glob_pat):
                try:
                    content = fp.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError):
                    continue
                if rx.search(content):
                    result.fail(f"{msg}: {fp.relative_to(project)}")
    else:
        for rule in manifest.get("forbidden_grep") or []:
            if "src/jobs" in (rule.get("path_glob") or ""):
                for fp in _grep_paths(project, rule["path_glob"]):
                    if re.search(rule["pattern"], fp.read_text(encoding="utf-8"), re.I):
                        result.warn(f"[scaffold] {rule.get('message')}: {fp.name}")

    # Production registry conditionals
    if reg and not scaffold:
        prod_req = manifest.get("production_required_if_registry") or {}
        for key, rel_path in prod_req.items():
            if reg.get(key):
                if not (project / rel_path).is_file():
                    result.fail(f"Registry {key}: true — missing {rel_path}")

        for item in manifest.get("production_warnings") or []:
            rel = item.get("path") or ""
            if not (project / rel).is_file():
                result.warn(item.get("message") or f"Missing {rel}")

    # orchestrator must define chat_pipeline
    orch = project / "src" / "agents" / "orchestrator.py"
    if orch.is_file():
        if "def chat_pipeline" not in orch.read_text(encoding="utf-8"):
            result.fail("orchestrator.py must define chat_pipeline() (B3)")
    elif not scaffold:
        result.fail("Missing src/agents/orchestrator.py (B3)")

    # docs/HERMES.md slim policy (B11)
    hermes_doc = project / "docs" / "HERMES.md"
    if hermes_doc.is_file():
        hbody = hermes_doc.read_text(encoding="utf-8")
        for phrase in manifest.get("hermes_md_any_phrases") or []:
            if phrase not in hbody:
                result.fail(f"docs/HERMES.md missing: {phrase} (B11)")

    # Live Hermes profile slim check (B11)
    if not scaffold:
        eff_script = CLIO_ROOT / "scripts" / "hermes" / "check-hermes-efficiency.sh"
        if eff_script.is_file():
            proc = subprocess.run(
                ["bash", str(eff_script), slug],
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                result.fail(f"Hermes efficiency failed for profile {slug} (B11) — ./run.sh hermes-slim")
                for line in (proc.stdout or "").strip().splitlines():
                    if "FAIL" in line:
                        result.fail(f"  hermes: {line.strip()}")

    # souls check if available
    souls_script = project / "scripts" / "check_souls.py"
    if souls_script.is_file():
        proc = subprocess.run(
            [sys.executable, str(souls_script)],
            cwd=project,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            result.fail("check_souls.py failed (B9)")
            if proc.stdout:
                for line in proc.stdout.strip().splitlines()[:5]:
                    result.fail(f"  souls: {line}")

    for w in result.warnings:
        print(f"  WARN  {w}")
    for e in result.errors:
        print(f"  FAIL  {e}")
    if result.ok and not result.warnings:
        print("  OK    All barricades passed")
    elif result.ok:
        print("  OK    Passed with warnings")

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Clio architecture barricades")
    parser.add_argument("project", nargs="?", help="Agent project path (default: all registry)")
    parser.add_argument("--scaffold", action="store_true", help="Lenient mode for fresh scaffold")
    args = parser.parse_args()

    if yaml is None:
        print("FAIL  Install PyYAML: pip install pyyaml", file=sys.stderr)
        return 1

    projects: list[Path] = []
    if args.project:
        p = Path(args.project)
        if not p.is_absolute():
            p = (Path.cwd() / p).resolve()
        projects = [p]
    else:
        projects = [CLIO_ROOT]
        if REGISTRY.is_file() and yaml is not None:
            reg = yaml.safe_load(REGISTRY.read_text(encoding="utf-8")) or {}
            extra = [
                (CLIO_ROOT / path).resolve()
                for agent in reg.get("agents") or []
                if agent.get("barricades") is not False
                for path in [agent.get("path")]
                if path
            ]
            if extra:
                projects = extra

    if not projects:
        projects = [CLIO_ROOT]

    print("Clio architecture barricades")
    print(f"Manifest: {MANIFEST.name} · mode: {'scaffold' if args.scaffold else 'production'}")

    all_ok = True
    for proj in projects:
        if not proj.is_dir():
            print(f"\n{proj.name}\n  FAIL  Directory not found")
            all_ok = False
            continue
        res = check_project(proj, scaffold=args.scaffold)
        if not res.ok:
            all_ok = False

    print()
    if all_ok:
        print("Summary: PASS")
        return 0
    print("Summary: FAIL — see docs/architecture/BARRICADES.md")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
