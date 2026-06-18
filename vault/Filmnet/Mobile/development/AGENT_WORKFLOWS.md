---
tags:
  - filmnet
  - mobile
aliases:
  - "AGENT WORKFLOWS"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/AGENT_WORKFLOWS.md
source_sha: ce528b77b325083effc97ac59721092c128395037aa0be5fbaed7e18613dfe0a
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Agent workflows — index

**Procedures live in project skills** (one `SKILL.md` per workflow). This file is an index only — edit the skill, not a duplicate here.

After changing any skill under `.cursor/skills/`, run:

```bash
./scripts/sync-agent-skills.sh
```

That copies skills to `.claude/skills/` for Claude Code CLI. Cursor loads both paths.

---

## Rules (always)

[AI_AGENTS.md](./AI_AGENTS.md) · [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md) · [CLAUDE.md](../../CLAUDE.md)

---

## Skills (procedures)

| Skill | Path | Use for |
|-------|------|---------|
| `filmnet-kmp-core` | [.cursor/skills/filmnet-kmp-core/SKILL.md](../../.cursor/skills/filmnet-kmp-core/SKILL.md) | Any implementation, done checklist |
| `filmnet-android-ui-tests` | [.cursor/skills/filmnet-android-ui-tests/SKILL.md](../../.cursor/skills/filmnet-android-ui-tests/SKILL.md) | adb, Gradle UI tests, Xiaomi |
| `filmnet-tablet-layout` | [.cursor/skills/filmnet-tablet-layout/SKILL.md](../../.cursor/skills/filmnet-tablet-layout/SKILL.md) | TABLET-01, HomeLayoutResolver |
| `filmnet-ios-kmp` | [.cursor/skills/filmnet-ios-kmp/SKILL.md](../../.cursor/skills/filmnet-ios-kmp/SKILL.md) | Shared.framework rebuild |
| `filmnet-jira` | [.cursor/skills/filmnet-jira/SKILL.md](../../.cursor/skills/filmnet-jira/SKILL.md) | FS Jira tasks |
| `filmnet-pre-push-review` | [.cursor/skills/filmnet-pre-push-review/SKILL.md](../../.cursor/skills/filmnet-pre-push-review/SKILL.md) | Pre-push / BLOCKERS |

Claude Code mirror: `.claude/skills/` (same content after sync).

Invoke in chat: `/filmnet-android-ui-tests` (Cursor) or ask Claude to use the skill by name.

---

## Subagents (team)

[AGENTS_TEAM.md](./AGENTS_TEAM.md) — when to use skills vs subagents, Cursor vs Claude.

---

## Deep docs (not skills)

| Topic | Document |
|-------|----------|
| Tablet spec | [HOME_TABLET_LAYOUT.md](./HOME_TABLET_LAYOUT.md) |
| Jira rules | [JIRA.md](./JIRA.md) |
| Test plan | [docs/testing/TEST_PLAN.md](../testing/TEST_PLAN.md) |
