---
tags:
  - filmnet
  - mobile
aliases:
  - "PRE PUSH REVIEW"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/PRE_PUSH_REVIEW.md
source_sha: 1359a0e2c0ad2cfe3876c04fa461310fe612e936a3d8b8863fa29109b3b256a6
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Pre-push review workflow (Filmnet-KMP)

**Goal:** Catch architecture, MVVM, localization, and design-system issues **before** push — without replacing mechanical CI or human PR review.

This repo uses a **layered gate** model. Each layer has a different job; none duplicates the others.

---

## Layers

| Layer | When | Tool | Blocks? |
|-------|------|------|---------|
| **1. Mechanical** | `git commit` | `.githooks/pre-commit` → `./gradlew preCommitVerification` | Yes (Detekt, unit tests) |
| **2. Semantic (local)** | Before `git push` (recommended) | `./scripts/claude-pre-push-review.sh` (Claude Code CLI) | Optional (strict mode) |
| **3. Branch policy** | `git push` | `.githooks/pre-push` → no direct push to `main` / `develop` | Yes |
| **4. CI** | Pull request | GitHub Actions (`preCommitVerification`, iOS checks) | Yes on merge |
| **5. Human** | Pull request | CODEOWNERS (`@benjimkh`) | Yes on merge |

**Roles (recommended):**

- **Implementer** — Cursor / Claude Code / you: design + code, follow [AI_AGENTS.md](./AI_AGENTS.md) + [AGENT_WORKFLOWS.md](./AGENT_WORKFLOWS.md).
- **Local reviewer** — Claude Code CLI: read-only diff review via [claude-review-rubric.md](../../scripts/claude-review-rubric.md).
- **Merge reviewer** — Code owner on GitHub.

---

## One-time setup

```bash
# Git hooks (Detekt/tests + protected branches)
git config core.hooksPath .githooks

# Claude Code CLI (semantic review)
# Install: https://docs.anthropic.com/en/docs/claude-code
claude --version

# Optional: run Claude review automatically on every push (opt-in)
git config filmnet.claudePrePushReview true
# Optional: block push when review says REQUEST_CHANGES or lists BLOCKERS
git config filmnet.claudePrePushReviewStrict true
```

Reports are written to **`.claude-review/latest.md`** (gitignored).

---

## Daily workflow

1. Implement on a feature branch.
2. Commit (hook runs `preCommitVerification` unless `--no-verify`).
3. **Before push**, run semantic review:

   ```bash
   ./scripts/claude-pre-push-review.sh
   ```

4. Fix anything under **BLOCKERS**; address **SHOULD FIX** when reasonable.
5. Push feature branch → open PR → wait for CI + code owner.

### Cursor agent

When acting as implementer, the agent should:

1. Finish the task and run `./gradlew preCommitVerification` when shared Kotlin changed.
2. Run `./scripts/claude-pre-push-review.sh` before telling you the branch is ready to push.
3. Fix **BLOCKERS** from `.claude-review/latest.md` and re-run review if the diff changed materially.

---

## Script reference

**Command:** `./scripts/claude-pre-push-review.sh`

| Variable / config | Purpose |
|-------------------|---------|
| `CLAUDE_REVIEW=0` | Skip review entirely |
| `CLAUDE_REVIEW=1` | Force review from pre-push hook even if git config is off |
| `CLAUDE_REVIEW_BASE=main` | Compare against `origin/main` (default: `origin/develop` if present) |
| `CLAUDE_REVIEW_STRICT=1` | Exit `1` on `REQUEST_CHANGES` or non-empty **BLOCKERS** |
| `CLAUDE_REVIEW_MODEL=sonnet` | Override Claude model alias |
| `CLAUDE_REVIEW_MAX_BUDGET_USD=1.00` | Cap API spend for one run |
| `CLAUDE_REVIEW_MAX_DIFF_BYTES=120000` | Truncate huge diffs (stat + partial patch still sent) |
| `git config filmnet.claudePrePushReview true` | Hook runs script on every push |
| `git config filmnet.claudePrePushReviewStrict true` | Hook fails push when review fails strict checks |

**Bypass push hook (all checks):** `git push --no-verify` (use sparingly).

**Reviewer rubric:** [scripts/claude-review-rubric.md](../../scripts/claude-review-rubric.md)

---

## Why Claude review is advisory by default

- **Latency & cost** — every push would call the API.
- **Large diffs** — may be truncated; human + CI still matter.
- **False positives** — strict blocking is opt-in (`CLAUDE_REVIEW_STRICT` / `filmnet.claudePrePushReviewStrict`).

Mechanical quality remains enforced by **pre-commit** and **CI**; Claude adds **architecture and product-rule** eyes.

---

## Related docs

- [AI_AGENTS.md](./AI_AGENTS.md) — implementer checklist
- [GITHUB_BRANCH_PROTECTION.md](./GITHUB_BRANCH_PROTECTION.md) — `main` / `develop` + CODEOWNERS
- [DETEKT_GUIDE.md](../standards/DETEKT_GUIDE.md) — pre-commit hook details
