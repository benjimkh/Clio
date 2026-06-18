---
tags:
  - filmnet
  - mobile
aliases:
  - "AGENTS TEAM"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/AGENTS_TEAM.md
source_sha: 17864f7174199a7bf666c394e0440d67520e7f9f0dc3333267e9ba15798a3e9e
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Agent team — skills, subagents, Cursor vs Claude Code

How Filmnet-KMP splits work across **skills** (procedures), **rules** (constraints), **subagents** (isolated context), and **Claude Code CLI** (review). Based on [Cursor Skills](https://cursor.com/docs/skills), [Claude Code skills](https://code.claude.com/docs/en/skills), and [Claude subagents](https://code.claude.com/docs/en/sub-agents).

---

## Three layers (do not mix them)

| Layer | What | Where | Loads when |
|-------|------|-------|------------|
| **Rules** | Short constraints (MVVM, tokens) | `AI_AGENTS.md`, `.cursor/rules/*.mdc` | Every matching session |
| **Skills** | Multi-step workflows (deploy, UI test, Jira) | `.cursor/skills/*/SKILL.md` | When relevant or `/skill-name` |
| **Subagents** | Long/noisy work in a **fresh context** | `.cursor/agents/`, `.claude/agents/` | Parent delegates |

**CLAUDE.md** = always-on project brain (architecture, graphify, links). **Do not** paste full workflows into CLAUDE.md — use skills ([Agent Skills spec](https://agentskills.io)).

**Index:** [AGENT_WORKFLOWS.md](./AGENT_WORKFLOWS.md) lists skills; procedures live inside each `SKILL.md`.

---

## Skills — one file per workflow

| Skill | Procedure |
|-------|-----------|
| `filmnet-kmp-core` | Implementation + done checklist |
| `filmnet-android-ui-tests` | adb, Gradle, MIUI install |
| `filmnet-tablet-layout` | TABLET-01, sizing SSOT |
| `filmnet-ios-kmp` | `build-framework.sh` |
| `filmnet-jira` | FS tickets |
| `filmnet-pre-push-review` | `claude-pre-push-review.sh` |

**Edit** `.cursor/skills/<name>/SKILL.md`, then:

```bash
./scripts/sync-agent-skills.sh
```

| Tool | Discovers skills from |
|------|------------------------|
| **Cursor** | `.cursor/skills/`, `.claude/skills/`, `.agents/skills/` |
| **Claude Code** | `.claude/skills/` (synced copy) |

Optional per skill: `paths` (file globs), `references/` (long docs), `scripts/` (executables) — see Cursor docs.

**Skills vs subagents:** Use a **skill** for a repeatable procedure the main agent follows. Use a **subagent** when output is huge (test logs, repo exploration) or you need parallel work.

---

## Subagents — keep few and specific

### Cursor (built-in via Task tool)

| Subagent | Use | Avoid |
|----------|-----|-------|
| **explore** | Broad codebase search, unknown feature areas | Known file path |
| **shell** | Gradle, adb, long scripts | `git status` |
| **generalPurpose** | Multi-step research explore didn’t finish | Single file read |
| **browser** | Web/MCP UI | Filmnet app code |

### Cursor (project — `.cursor/agents/`)

| Agent | readonly | When |
|-------|----------|------|
| **filmnet-device-tests** | no | Android UI test runs, MIUI install, `am instrument` |
| **filmnet-explore-kmp** | yes | Architecture / “where is X?” before big refactors |

Descriptions must be **specific** — vague agents are never delegated to.

### Claude Code (`.claude/agents/`)

| Agent | When |
|-------|------|
| **filmnet-reviewer** | Read-only MVVM/design review (ad-hoc; script preferred for push) |
| **filmnet-device-tests** | Same as Cursor device-test runner |

Restart Claude Code after adding agent files. Managed via `/agents` in Claude Code.

**Do not** create dozens of subagents — 2–3 custom ones plus built-ins is enough.

---

## Recommended team roles

| Role | Tool | Action |
|------|------|--------|
| **Implementer** | Cursor or Claude Code | Code + skill `filmnet-kmp-core` + `preCommitVerification` |
| **Explorer** | `filmnet-explore-kmp` or `explore` | Read-only map before edit |
| **Test runner** | `filmnet-device-tests` or `shell` | Device UI tests, return summary |
| **Local reviewer** | `claude-pre-push-review.sh` or `filmnet-reviewer` | BLOCKERS in `.claude-review/latest.md` |
| **Merge reviewer** | GitHub CODEOWNERS | PR on protected branches |

---

## Example flows

### New feature (unknown area)

1. Parent reads `AI_AGENTS.md` + platform guide.
2. Delegate **filmnet-explore-kmp** (or `explore`): “Where does home widget pagination live?”
3. Parent implements using **filmnet-kmp-core**.
4. `preCommitVerification` + relevant skill (e.g. UI tests).

### Tablet test on Xiaomi

1. Parent invokes **filmnet-android-ui-tests** skill (or `/filmnet-android-ui-tests`).
2. Delegate **filmnet-device-tests** for install + `am instrument`.
3. Parent fixes code if FAIL; **filmnet-jira** if ticket sync requested.

### Ready to push

1. `./gradlew preCommitVerification`
2. **filmnet-pre-push-review** skill → `./scripts/claude-pre-push-review.sh`
3. Fix BLOCKERS; human pushes.

---

## Cursor vs Claude Code

| | Cursor | Claude Code CLI |
|---|--------|-----------------|
| Entry | Rules + skills + chat | `CLAUDE.md` |
| Skills | `.cursor/skills/` | `.claude/skills/` (sync) |
| Subagents | Task + `.cursor/agents/` | `.claude/agents/` + Agent tool |
| Best for | IDE implementation, visual diffs | Terminal, pre-push review, automation |
| Graphify hook | `.cursor/hooks.json` | `.claude/settings.json` PreToolUse |

Many teams use **Cursor to implement** and **Claude Code to review** before push; both read the same skills after `sync-agent-skills.sh`.

---

## Personal vs project

| Path | Scope |
|------|--------|
| `.cursor/skills/`, `.claude/skills/` | This repo (git) |
| `~/.cursor/skills/` | Your machine, all projects |
| `~/.cursor/skills-cursor/` | **Do not edit** (Cursor built-ins) |

---

## Related

- [AGENT_WORKFLOWS.md](./AGENT_WORKFLOWS.md) — skill index
- [.cursor/skills/README.md](../../.cursor/skills/README.md)
- [PRE_PUSH_REVIEW.md](./PRE_PUSH_REVIEW.md)
- [JIRA.md](./JIRA.md)
