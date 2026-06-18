---
tags:
  - filmnet
  - mobile
aliases:
  - "AI AGENTS"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/AI_AGENTS.md
source_sha: c9efab161c4c41caf6d24606a81506c49b92db3a597d9fa52edb56f9e35805c9
synced_at: 2026-06-10T11:49:16+00:00
upstream_status: active
clio_mirror: true
---

# AI agent guide (Filmnet-KMP)

**Audience:** Cursor, Claude Code, Copilot, and other coding agents.  
**Human developers:** use [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md) as the main hub.

| File | Role |
|------|------|
| **This file (AI_AGENTS.md)** | **Rules** — what you must / must not do |
| **[.cursor/skills/](../../.cursor/skills/README.md)** | **Procedures** — one `SKILL.md` per workflow |
| **[.claude/skills/](../../.claude/skills/)** | Same skills for Claude Code (run `./scripts/sync-agent-skills.sh` after edits) |
| **[AGENT_WORKFLOWS.md](./AGENT_WORKFLOWS.md)** | Index of skills (not duplicate procedures) |
| **[AGENTS_TEAM.md](./AGENTS_TEAM.md)** | Skills vs subagents, Cursor vs Claude |
| **[CLAUDE.md](../../CLAUDE.md)** | Claude Code entry + graphify |

---

## Before you write code

1. Read **[DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md)** (structure + doc map).
2. Open the **row** in the doc map that matches the task (architecture, localization, player, etc.).
3. For Android UI → [ANDROID_MOBILE_GUIDE.md](./ANDROID_MOBILE_GUIDE.md).  
   For iOS UI → [IOS_DEVELOPMENT.md](./IOS_DEVELOPMENT.md) + [IOS_PERFORMANCE_RULES.md](../standards/IOS_PERFORMANCE_RULES.md).
4. Confirm scope: [docs/kb/SCOPE_AND_REDIRECTS.md](../kb/SCOPE_AND_REDIRECTS.md) · [docs/kb/CLIENT_APPS.md](../kb/CLIENT_APPS.md).

---

## Non‑negotiable rules

| Rule | Why |
|------|-----|
| **MVVM** — no business logic in Compose/SwiftUI | Logic belongs in `features/*` / `core/*` ViewModels and use cases |
| **Localize** all user-visible strings | `StringKey` + EN/FA maps; never hardcode copy in `apps/*` |
| **Android first paint = shimmer**, not full-screen spinner | [ANDROID_MOBILE_GUIDE.md § Loading UI](./ANDROID_MOBILE_GUIDE.md#loading-ui-shimmer-first) |
| **iOS: rebuild Shared** after KMP changes | `./apps/iosApp/build-framework.sh` |
| **Design system tokens only** | No raw hex/spacing in app UI — [DESIGN_SYSTEM_ENFORCEMENT.md](../standards/DESIGN_SYSTEM_ENFORCEMENT.md) |
| **Do not** add `features/*` → `apps/*` dependencies | Apps depend on features; never the reverse |
| **Do not** `new` repositories/ViewModels in UI | Koin / `DIHelper` + `koinInject()` (Android) |
| **Ask before** new Gradle modules or large refactors | Record decisions in `docs/architecture/` or the hub doc |
| **Do not** commit unless the user asks | User may have uncommitted WIP |
| **Match existing style** in touched files | No drive-by refactors or extra markdown unless requested |
| **Jira FS tickets** follow unified summary + labels; **description starts with Business benefits**; **comments in Finglish** | `[KMP] Platform — Area — Outcome`; `h2. Business benefits` (2–4 bullets); ticket comments = Persian Latin + English tech terms; load `filmnet-jira` skill — [JIRA.md](./JIRA.md) |

---

## Task checklist

Use this for every implementation task:

- [ ] Identified correct module (`features/*` vs `apps/*` vs `core/*`)
- [ ] ViewModel/state/events in shared Kotlin if behavior is cross-platform
- [ ] New strings added to `StringKey` + `EnglishStrings` / `PersianStrings`
- [ ] Android: skeleton for initial load; spinner only for refresh/overlay/actions
- [ ] iOS: wrapper updated if new `PackagesState` (or similar) fields added to KMP
- [ ] Ran `./gradlew preCommitVerification` or relevant compile task when Kotlin changed
- [ ] Before push: ran `./scripts/claude-pre-push-review.sh` and fixed **BLOCKERS** — [PRE_PUSH_REVIEW.md](./PRE_PUSH_REVIEW.md)
- [ ] No secrets, tokens, or `println` of credentials in new code
- [ ] Detekt-clean for touched Kotlin (unused imports, etc.)
- [ ] **Jira:** if creating/updating FS tickets — summary matches unified pattern; labels not `team-*`; **description has `h2. Business benefits`**; **comments in Finglish**; ran `python3 scripts/jira_issue_format.py` when scripting

---

## Where to put new code

```text
Business logic, API, state     →  features/<feature>/ or core/<module>/
Layout tokens + home tablet math →  designSystem/sizing (HomeLayoutResolver, WidgetLayout)
Android Compose UI             →  apps/androidMobileApp/.../ui/
iOS SwiftUI                    →  apps/iosApp/iosApp/
Shared DI bootstrap            →  core/shared (DIHelper, PlatformModules)
DTOs, deeplinks, widgets       →  core/models
HTTP client                    →  core/network
```

**Reference feature for clean arch:** `features/home` — see [CLEAN_ARCHITECTURE_STANDARDS.md](../architecture/CLEAN_ARCHITECTURE_STANDARDS.md).

---

## Common mistakes (avoid)

- Putting API calls or validation inside `@Composable` / Swift `View` bodies
- Using `GlobalContext.get()` in new Compose code (prefer `koinInject()`)
- Nested `StringKey.Settings.Foo()` on iOS (use `StringKey.SettingsFoo()`)
- Forgetting to export new `PackagesState` fields → iOS compile errors
- `ViewModifier` with `Content` that doesn’t compile on Swift — prefer wrapper `View` structs on iOS
- Full-screen `CircularProgressIndicator` on empty Home/Search/Category first load
- Editing unrelated files “while you’re here”
- Creating Jira tasks like `Player — foo` without `[KMP]` prefix or `app-kmp` / `area-*` labels

---

## How to cite docs in PRs / replies

Tell the agent or reviewer:

> Follow `DEVELOPMENT_GUIDELINES.md` and `docs/development/AI_AGENTS.md` — [specific guide link].

Examples:

- Shimmer: `docs/development/ANDROID_MOBILE_GUIDE.md#loading-ui-shimmer-first`
- iOS framework: `docs/development/IOS_DEVELOPMENT.md#shared-framework-rebuild-required`

---

## Workflows & tools

| Resource | Cursor | Claude Code |
|----------|--------|-------------|
| `.cursor/skills/*/SKILL.md` | ✅ | — |
| `.claude/skills/*/SKILL.md` | ✅ (also loaded) | ✅ |
| [AI_AGENTS.md](./AI_AGENTS.md) | ✅ Rules | ✅ Rules |
| [CLAUDE.md](../../CLAUDE.md) | Optional | ✅ Auto-loaded |
| [.cursor/agents/](../../.cursor/agents/) | ✅ Custom subagents | — |
| [.claude/agents/](../../.claude/agents/) | — | ✅ Custom subagents |

After editing skills: `./scripts/sync-agent-skills.sh`

---

## Related agent docs

- [AGENTS_TEAM.md](./AGENTS_TEAM.md) — Cursor subagents, implementer vs reviewer roles
- [PRE_PUSH_REVIEW.md](./PRE_PUSH_REVIEW.md) — layered gates; Claude CLI reviewer before push
- [docs/agents.md](../agents.md) — short entry point
- [docs/standards/CODING_STANDARDS.md](../standards/CODING_STANDARDS.md) — Kotlin null safety, nesting limits
- [JIRA.md](./JIRA.md) — FS project rules; Anna/Hermes: `~/Desktop/Develop/HERMES/Anna`

---

## Recording new decisions

When you introduce a pattern or module boundary change:

1. Update [MODULE_BOUNDARIES.md](../architecture/MODULE_BOUNDARIES.md) or [ARCHITECTURE_SUMMARY.md](../architecture/ARCHITECTURE_SUMMARY.md) if architectural
2. Add a one-line pointer in [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md) doc map if a new guide is created
3. Do **not** duplicate long prose in multiple files — link once
