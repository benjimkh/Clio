---
tags:
  - filmnet
  - mobile
aliases:
  - "GITHUB BRANCH PROTECTION"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/GITHUB_BRANCH_PROTECTION.md
source_sha: d37f79fe0b96936e37d90d20645b8df07edad4f28ff3aecf228cd248fe925a34
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# GitHub branch protection (Filmnet)

Goal: collaborators **cannot push directly** to `main` / `develop`; every change goes through a PR with **`@benjimkh` code-owner approval**; after you approve, **they may merge** the PR on GitHub.

Local git hooks (`.githooks/pre-push`) catch mistakes on your machine. **GitHub settings below enforce this for the whole team.**

---

## 1. Collaborator roles

| Person | GitHub role | Can do |
|--------|-------------|--------|
| `@benjimkh` (you) | **Admin** | Approve PRs (code owner), merge anytime; direct push via bypass if needed |
| Everyone else | **Write** (not Admin) | Feature branches, open PRs, **merge after your approval** — not direct push to `main` / `develop` |

**Settings → Collaborators and teams** — give collaborators **Write** only.

---

## 2. CODEOWNERS (already in repo)

[`.github/CODEOWNERS`](../../.github/CODEOWNERS) sets `@benjimkh` as owner of **all paths** (`*`). With branch protection (step 3), every PR requires your review before merge.

To add a second reviewer later, append them on the `*` line, e.g. `* @benjimkh @other-lead`.

---

## 3. GitHub ruleset (fastest — import JSON)

Use the tracked ruleset instead of clicking through legacy branch protection:

1. **Settings → Rules → Rulesets → New ruleset → Import a ruleset**
2. Select [`.github/rulesets/filmnet-protected-branches.json`](../../.github/rulesets/filmnet-protected-branches.json)
3. Review → **Create**

That ruleset applies to **`main`** and **`develop`** and configures:

| Rule | Effect |
|------|--------|
| **Pull request** | Changes to `main` / `develop` only via PR; 1 approval + **Code Owners** review (`@benjimkh`) |
| **Deletion / non-fast-forward** | No branch delete or force-push |
| **Bypass** | `@benjimkh` only — optional direct push / bypass in emergencies (`actor_id` `43537367`) |

Collaborators: feature branch → PR → **you approve** → **they merge** on GitHub.

See [`.github/rulesets/README.md`](../../.github/rulesets/README.md) for optional CI status checks and bypass `actor_id` notes.

### Manual branch protection (fallback)

If you prefer the old UI or import is unavailable:

**Settings → Branches → Add branch protection rule**

### Branch name pattern

- `main`
- Repeat for `develop`

### Enable these options

| Option | Setting |
|--------|---------|
| **Require a pull request before merging** | On |
| ↳ Required approvals | `1` (or more if you want) |
| ↳ **Require review from Code Owners** | On |
| ↳ Dismiss stale pull request approvals when new commits are pushed | On (recommended) |
| **Require status checks to pass** | On — **Pre-commit verification / preCommitVerification**; **iOS verification / iosVerification** when iOS/KMP paths change |
| **Require conversation resolution before merging** | On (recommended) |
| **Do not allow bypassing the above settings** | Off for admins, or On if you want PR rules to apply to you too |
| **Restrict who can push to matching branches** | **Off** — otherwise collaborators cannot merge even after approval |
| **Allow force pushes** | Off |
| **Allow deletions** | Off |

**Do not enable “Restrict who can push”** if collaborators should merge approved PRs themselves. The **require pull request** rule already blocks direct pushes to `main` / `develop`.

Collaborators push **feature branches**, open PRs, wait for your **code-owner approval**, then click **Merge**.

---

## 4. Local git hooks (each clone)

```bash
git config core.hooksPath .githooks
```

- **`pre-commit`** — runs `./gradlew preCommitVerification` (Detekt + unit tests).
- **`pre-push`** — blocks direct push to `main` / `develop` unless `git config user.email` is listed in [`.githooks/protected-branch-push-allowlist`](../../.githooks/protected-branch-push-allowlist) (you only). Optionally runs [Claude semantic review](../../scripts/claude-pre-push-review.sh) when `git config filmnet.claudePrePushReview true` — see [PRE_PUSH_REVIEW.md](./PRE_PUSH_REVIEW.md).

Collaborators: use feature branches → PR → wait for `@benjimkh` review → merge on GitHub.

---

## 5. Quick verification

After setup, as a **non-admin test account** (or ask a collaborator):

1. `git push origin feature/my-branch` → should succeed.
2. `git push origin feature/my-branch:main` → should be **rejected by GitHub**.
3. Open a PR → merge disabled until **@benjimkh** approves → collaborator can **Merge**.

---

## Related docs

- [DETEKT_GUIDE.md](../standards/DETEKT_GUIDE.md) — pre-commit hook and Detekt policy
- [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md) — branching workflow
