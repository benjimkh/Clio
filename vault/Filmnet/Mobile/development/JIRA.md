---
tags:
  - filmnet
  - mobile
  - development
categories:
  - teams
  - mobile
  - development
aliases:
  - "JIRA"
created: 2026-06-13
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/JIRA.md
source_sha: bf2bc972e92984b0fd9e7eb8d200fb9d34c865ddb41951d675b90c6e6d8ce02d
synced_at: 2026-06-13T06:53:09+00:00
upstream_status: active
clio_mirror: true
---

# Jira — Scratnet rules (Filmnet-KMP)

Reference for creating and updating issues on **https://issues.scratnet.com** (Jira Server 9.x).  
Credentials: `.jira.env` (gitignored) · verify: `./scripts/jira-check.sh`

Anna (full sync / dashboard): `~/Desktop/Develop/HERMES/Anna` · `docs/JIRA.md` · `./run.sh jira-check`

---

## Connection

| Setting | Value |
|---------|--------|
| Base URL | `https://issues.scratnet.com` |
| API | REST **v2** (auto-detected) |
| Auth | `Authorization: Bearer <PAT>` (username in `JIRA_EMAIL`) |
| Primary app project | **FS** (Filmnet) |

```bash
./scripts/jira-check.sh
```

Copy `.jira.env.example` → `.jira.env`, or reuse Anna’s `.env` (script falls back automatically).

---

## Filmnet-KMP default — what to create (from now on)

**When creating issues for this repo (agents, scripts, Benji asks):**

| Create | When |
|--------|------|
| **Task** | Default for all new work |
| **Sub-task** | Steps inside one Task only (when breakdown is needed) |
| **Epic** | **Only when Benji explicitly asks** for an epic |

**Do not create User Stories** — on FS the issue type is **Story** (`10001`). Do not use it for new tickets. Use **Task** instead.

- ❌ Do not create **Story** / “User Story”
- ✅ Create **Task** + **Sub-task** (if needed)
- ✅ Create **Epic** only when requested

Existing **Story** issues in Jira may stay as-is; do not convert them unless asked. New work = **Task**.

---

## Unified titles & labels (mandatory for new work)

Benji owns **KMP + legacy**, **Android + iOS**, **mobile + tablet**. Every **new** FS ticket (agents, scripts, manual create) must follow this pattern — established 2026-06.

### Task summary pattern (human-readable + minimal brackets)

**Goal:** Titles must read clearly on the board **and** always show which codebase they belong to.

```
[{App}] {Human-readable title}
```

**Non-negotiable:** Every **Task** summary **must** start with exactly one app-scope bracket:

| Start with | When |
|------------|------|
| `[KMP]` | Filmnet-KMP repo only (default for this project) |
| `[Legacy]` | Filmnet Old / legacy Android or iOS only |
| `[KMP+Legacy]` | Both codebases must ship the same change |

Never create a Task without `[KMP]`, `[Legacy]`, or `[KMP+Legacy]` — not even if `app-kmp` / `app-legacy` labels are set. The bracket is what humans scan on the board; labels are for JQL.

| Bracket tag | Values | In title? |
|-------------|--------|-----------|
| **App** | `[KMP]` · `[Legacy]` · `[KMP+Legacy]` | **Yes — always, first characters of the summary** |
| **Platform** | Android, iOS, Watch, Wear OS, Android TV | **No** — use labels + plain words in the title |
| **Form** | Mobile, Tablet | **No** — use labels |

**Why not `[KMP] [iOS] [Watch]`?** Jira already has labels for platform and form. Repeating them in brackets makes titles long and robotic without adding filter power. One `[KMP]` (or `[KMP+Legacy]`) plus a human title is enough.

**Human title rules (after `[App]`):**

- Write what a PM would say out loud — **feature or outcome first**.
- Name the platform in **plain words** when it matters: “Apple Watch…”, “Android home screen widgets…”, “Xiaomi tablet layout…”.
- **Do not** use em-dash taxonomy (`— Home —`, `— Player —`); use labels (`area-home`, `area-player`).
- **No** class names, paths, or jargon (`MVP`, `bootstrap`, `WatchConnectivity`) in the title.
- Keep **≤ ~80 characters** after the bracket tag.

**Good examples (preferred)**

| Summary | Labels (examples) |
|---------|-------------------|
| `[KMP] Apple Watch remote playback and Continue Watching` | `app-kmp`, `platform-ios`, `type-feature`, `area-cross-cutting` |
| `[KMP] Android Wear tiles for playback and Continue Watching` | `app-kmp`, `platform-android`, `type-feature` |
| `[KMP] Home screen widgets for Continue Watching and recommendations` | `app-kmp`, `platform-android`, `area-home`, `type-feature` |
| `[KMP] Separate audio and subtitle controls in the player` | `app-kmp`, `platform-android`, `platform-ios`, `area-player` |
| `[KMP] Expanded tablet home layout with navigation rail` | `app-kmp`, `platform-android`, `form-tablet`, `area-home` |
| `[KMP+Legacy] Live stream badge on home and category shelves` | `app-kmp`, `app-legacy`, `platform-ios`, `area-home` |
| `[Legacy] Fix rotation on Xiaomi tablet player` | `app-legacy`, `platform-android`, `form-tablet`, `area-player` |

**Legacy crash triage (Filmnet Old — two APKs):** put surface right after `[Legacy]`:

| Summary | When |
|---------|------|
| `[Legacy] TV — Leanback grid crash during scroll (9 users)` | `indra/tv` only |
| `[Legacy] Mobile — OTP screen crash on SMS unregister (5 users)` | `indra/app` phone only |
| `[Legacy] TV + Mobile — PlayerFragment crash after detach (18 users)` | Both APKs |

Do **not** use bare `[TV]` / `[Mobile]` without `[Legacy]` — that hides which codebase owns the fix.

**Epic Link (Sentry / Diagnostics bugs):** every **Bug** in the active sprint from prod crash triage must have **Epic Link** set:

| Source | Epic | Key |
|--------|------|-----|
| Sentry crash (incl. `(N users)` in title) | Sentry | **FS-2525** |
| Diagnostic API / `diagnostic-*` label | Diagnostics | **FS-2526** |
| Sentry + player/ExoPlayer cluster | Legacy playback | **FS-2524** |

Batch-fix sprint bugs: `python3 scripts/jira_link_sprint_bug_epics.py` (add `--dry-run` first). Athena auto-links new bugs via `HERMES/Athena/config/jira.yaml`.

**Optional second bracket** — only when the board is crowded and plain words are not enough:

| Summary | When |
|---------|------|
| `[KMP+Legacy] [Android TV] Leanback home rows for live channels` | Dual codebase **and** TV is non-obvious from the title alone |

**Legacy formats (still valid — do not use for new tickets)**

```
[{App}] {Platform} {Form} — {Area} — {Outcome}
[{App}] [{Platform}] [{Form}] {Title}   ← too many brackets; use single [App] instead
```

**Bad examples (do not create)**

| Wrong | Why |
|-------|-----|
| `[KMP] [iOS] [Watch] Apple Watch remote playback…` | Redundant brackets — use `[KMP] Apple Watch remote playback…` + labels |
| `[KMP] iOS — Watch — companion app MVP (…)` | Triple em-dash taxonomy + jargon |
| `[KMP] [Android] WidgetSnapshotStore sync hooks` | Extra bracket + class name |
| `Add OTP screen fix` | Missing `[KMP]` |

**Rename cheat sheet (Watch / Wear backlog)**

| Before | After |
|--------|-------|
| `[KMP] iOS — Watch — companion app MVP (remote playback + continue watching)` | `[KMP] Apple Watch remote playback and Continue Watching` |
| `[KMP] Android — Wear OS — companion tiles MVP (…)` | `[KMP] Android Wear tiles for playback and Continue Watching` |
| `Watch target — App Group, entitlements, WatchConnectivity bootstrap` | `Add Watch app target and shared App Group` |

### Sub-task summary pattern

Sub-tasks inherit context from the parent — **do not repeat** `[KMP]`, platform brackets, or parent wording.

```
{Plain English step — verb first}
```

| Parent | Sub-task |
|--------|----------|
| `[KMP] Home screen widgets for Continue Watching` | `Add Glance widget receivers and manifest entries` |
| `[KMP] Apple Watch remote playback and Continue Watching` | `Add Watch app target and shared App Group` |
| `[KMP] Apple Watch remote playback and Continue Watching` | `Mirror Live Activity controls on Watch Now Playing` |
| `[KMP] Expanded tablet home layout with navigation rail` | `Apply tablet shelf metrics on home feed` |

**Sub-task rules:** short, **human-readable**, verb-first. Technical names (classes, files, env vars) belong in the description only.

### Label taxonomy (use instead of `team-*`)

Apply on **every** new ticket. Cap at **~5 labels** per issue.

| Label | Meaning |
|-------|---------|
| `app-kmp` / `app-legacy` | Codebase (both when dual delivery) |
| `platform-android` / `platform-ios` / `platform-android-tv` | Target platform |
| `form-mobile` / `form-tablet` | Layout class |
| `type-feature` / `type-bugfix` / `type-tests` / `type-ux` / `type-maintenance` / `type-infra` | Kind of work |
| `area-auth` / `area-home` / `area-search` / `area-categories` / `area-category-detail` / `area-video-detail` / `area-player` / `area-packages` / `area-shell` / `area-cinema` / `area-artist` / `area-international` / `area-cross-cutting` | Product sector |
| `ux-shimmer` / `qa-device` | Optional refinements |

**Deprecated — never add on new tickets:** `team-mobile`, `team-kmp`, `team-android`, `team-ios`, `qa-ui-tests`, `test-sectors`, `player` (use `area-player`), bare `kmp`, `tablet`, `bug`.

**JQL cheatsheet**

```text
assignee = benji AND labels = app-kmp AND labels = form-tablet
assignee = benji AND labels = type-tests AND status = "To Do"
labels = app-kmp AND labels = app-legacy
```

### Dual codebase delivery

When work ships in **Filmnet Old + Filmnet-KMP**:

- Summary prefix: `[KMP+Legacy]`
- Labels: **both** `app-kmp` and `app-legacy`
- Description: `h2. Codebases delivered` — Legacy + KMP paths

### Business benefits (mandatory)

Every FS ticket description must include **`h2. Business benefits`** as the **first section** (before scope/DoD):

```
h2. Business benefits
* Increases … (revenue / retention / acquisition)
* Reduces … (support load / ops cost / incident risk)
```

- **2–4 bullets**, plain language for PM and stakeholders — not technical task lists.
- Agents: pass `business_benefits=[...]` to `scripts/jira_create_batch.create_task()`, or prepend manually.
- Validate: `python3 scripts/jira_issue_format.py description @path/to/description.txt`
- `create_task()` **raises** if the section is missing (unless `skip_business_benefits=True` for legacy batch scripts).

### Agent create checklist (before POST /issue)

- [ ] Task summary **starts with** `[KMP]`, `[Legacy]`, or `[KMP+Legacy]` then human-readable title
- [ ] Sub-task summary is **plain English**, verb-first (no `[KMP]` prefix, no repeated parent prefix)
- [ ] Labels use `app-*`, `platform-*`, `form-*`, `type-*`, `area-*` — not `team-*`
- [ ] Description starts with **`h2. Business benefits`** (2–4 bullets)
- [ ] Run `python3 scripts/jira_issue_format.py task '<summary>' label1,label2` (scripts enforce this automatically)
- [ ] Story Points via estimation API (`boardId=102`) when sized
- [ ] Scope/DoD in **description** only (task template below)
- [ ] Issue type is **Task** or **Sub-task** — not Story

**Enforcement in repo:** `.cursor/rules/jira-tickets.mdc` (always on) · `AI_AGENTS.md` · `filmnet-jira` skill · `scripts/jira_issue_format.py` called from `jira_create_*.py`.

---

## Agile best practices (how we use Jira)

These rules are adapted from:
- [Seven best practices for agile in Jira](https://community.atlassian.com/forums/Philadelphia-discussions/Seven-best-practices-for-agile-in-Jira-Medium-com/td-p/1074771)
- [Jira Task Template: A Simple Way to Organize Work Efficiently](https://community.atlassian.com/forums/App-Central-articles/10-Best-Templates-for-Jira-Jira-Task-Template-A-Simple-Way-to/ba-p/2935952)

**Principles (non-negotiable):**
- **Keep it simple (KISS)**: prefer the smallest number of issue types, fields, and workflow steps that still gives clear visibility.
- **Jira serves the team**: never change how we work just to satisfy Jira fields/statuses.
- **Minimize admin burden**: avoid “special-case” schemas and fragile rules that need constant maintenance.
- **Role-based permissions (where applicable)**: prefer roles over bespoke groups when setting project permissions.
- **Progress = done-done**: don’t report “90% done”. Break work small enough that “Done” is meaningful and frequent.
- **Respond to change**: keep tickets small and easily movable/splittable; avoid rigid long workflows.

**Operational defaults:**
- **Single-digit workflow**: don’t invent extra statuses; use the standard ones.
- **Small slices**: if you feel a ticket needs many statuses, it’s too big → split into Tasks/Sub-tasks.
- **Link everything**: connect code/PRs to Jira via ticket keys in branch names / commits / PR titles.

---

## Issue types — when to use what

Filmnet (FS) hierarchy for **new** work. **Match existing team patterns** — do not invent new structures.

### Epic → Tasks (Epic Link) — epic only when asked

Use when Benji requests an epic for a **feature or initiative** that splits into **independent deliverables** (platform, phase, or major chunk).

| Level | Issue type | Example |
|-------|------------|---------|
| Parent | **Epic** | FS-2012 Live Streaming — Home & Category |
| Children | **Task** | FS-2055 iOS, FS-2056 Android Mobile, FS-2057 Android TV |

- Link children with **Epic Link** (`customfield_10102`), not Sub-task.
- Each child has its own scope, DoD, assignee, status, and Story Points.
- Epic shows rollup on the **FS board** (board id **102**).

**Real examples:** FS-1844 (Epic) → FS-1862 (Task) · FS-2012 (Epic) → FS-2055/56/57 (Tasks)

### Task → Sub-tasks

Use **Sub-tasks** only for **steps inside one deliverable** — not for parallel platform work.

| Level | Issue type | Example |
|-------|------------|---------|
| Parent | **Task** | FS-2059 Android Home UI tests |
| Children | **Sub-task** | FS-2060 Compose test tags, FS-2061 UiTestHomeGate |

Sub-tasks share the parent’s context; they are wrong for iOS vs Android vs TV splits.

### Quick decision tree

```
Benji asked for an Epic?
  YES → Epic + Tasks (Epic Link) per platform/deliverable
  NO  → Single Task (default)
        Need implementation steps only?
          YES → Sub-tasks under that Task
          NO  → One Task is enough

Never create Story for new work.
```

### Issue type IDs (FS project)

| Type | ID | Create new? |
|------|-----|-------------|
| Epic | `10000` | Only when asked |
| Story | `10001` | **No** (legacy / product-owned) |
| Task | `10002` | **Yes** (default) |
| Sub-task | `10003` | **Yes** (under a Task) |
| Bug | `10004` | When reporting bugs |

---

## Task template (copy/paste)

Use this as the **default structure** for Task descriptions (and Sub-tasks if they need more context). Keep it concise; avoid documentation bloat.

The **summary field** must follow [Unified titles & labels](#unified-titles--labels-mandatory-for-new-work) — do not put the taxonomy only in the description.

```
h2. Business benefits
* … (revenue, retention, acquisition, ops cost, or risk — 2–4 bullets)

h2. Target codebase
* KMP: apps/iosApp, apps/androidMobileApp, features/*, core/*
* Legacy: Filmnet Old (when applicable)
* Reference: legacy Android for Android UI parity (not iOS)

h2. Task Summary
One sentence outcome (mirrors summary field).

h2. Details
* *Objective:* what outcome we need
* *Specifications:* platforms, modules, design tokens, localization, MVVM boundaries
* *Steps:* only if multi-step or non-obvious

h2. Associated Epic (if any)
* FS-XXXX (Epic Link — only if Benji asked for an Epic)

h2. Acceptance Criteria
* Condition 1…
* Condition 2…

h2. Dependencies / Blockers
* FS-XXXX / external

h2. Test Plan
* command(s) to run, fixtures/env vars, expected results

h2. Codebases delivered (dual-scope only)
* Legacy app + KMP — both in scope

h2. Notes
Any extra context, links, screenshots, docs.
```

**Sub-task rule:** a Sub-task should be “one clear step” with its own small DoD, not a parallel deliverable. Sub-task **summary** = short outcome only (see unified pattern above).

**Test-sector parents** may use `h2. Sector` + link to `docs/testing/TEST_SECTORS.md` instead of `h2. Target codebase` when generated by `scripts/jira_create_test_sectors_backlog.py`.

**If Benji explicitly asks for a User Story/Story:** use the same structure, but phrase *Task Summary* as a user outcome (“As a… I can…”), still keep it small, and split implementation into Tasks/Sub-tasks.

---

## Field reference

| Field | ID | Set via API? | Notes |
|-------|-----|--------------|-------|
| **Story Points** (board “Estimate”) | `customfield_10308` | **Board estimation API only** | See below — not standard `PUT /issue` |
| **Epic Link** | `customfield_10102` | Yes (`PUT /issue`) | Value = Epic issue key, e.g. `FS-2052` |
| **Epic Name** | `customfield_10104` | Yes, **after** converting to Epic | Required label on Epic swimlanes |
| **Epic Status** | `customfield_10103` | Usually workflow-driven | |
| **Sprint** | `customfield_10101` | Sometimes | Active sprint on board |
| Summary | `summary` | Yes | |
| Description | `description` | Yes | Jira wiki markup (`h2.`, `*`, `\|\|table\|\|`) |
| Assignee | `assignee` | Yes | `{"name": "benji"}` |
| Reporter | `reporter` | **No** (benji) | Not on create/edit screen — set in UI or ask admin |
| Time tracking / worklogs | — | **Disabled** on FS | Do not use worklogs; use Story Points |

---

## API rules (critical)

### ✅ Do

1. **Put content in issue fields** — summary, description, assignee, status, Epic Link, Story Points.
2. **Set Story Points** via Scrum board estimation API:

```http
PUT /rest/agile/1.0/issue/{KEY}/estimation?boardId=102
Content-Type: application/json

{"value": 5}
```

3. **Create Epic** in two steps:

```http
PUT /rest/api/2/issue/FS-XXXX
{"fields": {"issuetype": {"id": "10000"}}}

PUT /rest/api/2/issue/FS-XXXX
{"fields": {"customfield_10104": "Short epic title for board"}}
```

4. **Link tasks to Epic:**

```http
PUT /rest/api/2/issue/FS-2055
{"fields": {"customfield_10102": "FS-2052"}}
```

5. **Create Task** under FS:

```json
POST /rest/api/2/issue
{
  "fields": {
    "project": {"key": "FS"},
    "summary": "...",
    "description": "...",
    "issuetype": {"name": "Task"},
    "assignee": {"name": "benji"},
    "priority": {"name": "High"},
    "labels": ["team-ios"]
  }
}
```

6. **Transition status** via `/issue/{key}/transitions` — use exact status names from workflow below.

### ❌ Do not

| Wrong | Why |
|-------|-----|
| `PUT /issue` with `customfield_10308` | Returns *“not on the appropriate screen”* — use estimation API |
| Estimates or time logs in **comments** | Clutters tickets; use Story Points field |
| Estimates or time logs in **description** | Same — description is for scope/DoD only |
| Platform splits as **Sub-tasks** | Team uses Epic + Tasks for platforms |
| **Story** / User Story for new work | Use **Task** instead (Filmnet-KMP default) |
| **Epic** without explicit request | Use a single Task unless Benji asks for an epic |
| Set **reporter** via API (benji) | Blocked — reporter stays whoever creates unless admin |
| **Worklogs** | Time tracking disabled on FS project |

---

## Workflow (FS — common statuses)

Transition with exact names (case-sensitive):

| Status | Typical use |
|--------|-------------|
| To Do | New / not started |
| In Progress | Active development |
| Ready For QA | Dev done, ready for test |
| Ready for Deploy | Passed QA |
| Done | Complete |

To transition, use Jira UI or Anna’s `jira_sync._transition_issue()` helper.

---

## Test tickets — completion rule (mandatory)

For tickets whose scope is **writing tests** (UI tests, unit tests, fixtures, test tags/IDs, test runners/scripts, test docs):

- Mark the ticket **Done** as soon as:
  - tests are implemented, and
  - the test script/suite is runnable, and
  - the tests pass locally (or in CI if applicable).

Do **not** keep test-writing tickets in *Ready For QA* unless there is an explicit QA validation step beyond “tests pass”.

Move the Jira issue to **Done** immediately after the above criteria are met — do not proceed to the next test ticket until the current one is **Done** and verified.

---

## Agent rule — always keep Jira in sync

When working Jira tickets for this repo, **update Jira in the same session** as the code/tests:

| Event | Jira action |
|-------|-------------|
| Start work on a ticket | **In Progress** |
| Tests pass / scope complete (per rules above) | **Done** (test tickets) or **Ready For QA** (feature work awaiting QA) |
| Blocked | Comment on ticket with blocker + stay **In Progress** |
| Moving to next sub-task | Previous sub-task must be **Done** first |

Verify with `GET /issue/{key}?fields=status` or the board after every transition.

### Comment language (mandatory)

All ticket **comments** (ship notes, blockers, handoffs, progress) must be **Finglish** — Persian written in Latin script, with English for technical identifiers (commits, branches, class/API names, SDK names).

| ✅ Do | ❌ Don't |
|-------|----------|
| `Tamoom shod — merge shode be develop + main @ 5dcb7751` | Full English paragraphs on tickets |
| `preCommitVerification pass shod` | Persian script in dev comments (unless quoting UI) |
| Keep `ProductAnalyticsTracker`, `FCM`, commit hashes in English | |

Ticket **summaries** and **descriptions** stay in English per title/DoD conventions above.

---

## Recipes

### Split a feature into Epic + platform Tasks (only when epic is requested)

Example: FS-2012 (Epic) + FS-2055 / FS-2056 / FS-2057 (Tasks).

1. **Create Epic** (or convert an existing issue only if Benji asks) — set `customfield_10104` (Epic Name).
2. **Create one Task per platform** — full description (scope, DoD, acceptance criteria, test scenarios).
3. **Epic Link** each child → parent Epic key.
4. **Assignee** on each task (e.g. `benji`).
5. **Story Points** — child tasks (~5 SP each), Epic rollup (~sum, e.g. 13 SP).
6. **Labels** — e.g. `team-ios`, `team-android`, `team-android-tv`.
7. **Target codebase** in description when relevant (legacy Filmnet app vs **KMP** — iOS is KMP-only; Android mobile/TV may still be legacy).
8. **Do not** duplicate estimate/time info in comments or description.

### Create Sub-tasks under one Task

```json
POST /rest/api/2/issue
{
  "fields": {
    "project": {"key": "FS"},
    "parent": {"key": "FS-2059"},
    "summary": "Step title",
    "issuetype": {"name": "Sub-task"},
    "assignee": {"name": "benji"}
  }
}
```

### Convert legacy Story → Task (when cleaning the board)

Sub-tasks stay attached; only the parent type changes.

```http
PUT /rest/api/2/issue/FS-XXXX
{"fields": {"issuetype": {"id": "10002"}}}
```

Use when Benji asks to align old **Story** parents to the current **Task + Sub-task** style (e.g. Sprint 29 cleanup, 2026-06).

---

## Description template (Task under Epic)

Use Jira wiki markup in `description`:

```
h2. Target codebase
* KMP (apps/iosApp, apps/androidMobileApp) / legacy Android TV / etc.

h2. Description
Brief summary. Split from FS-XXXX Epic.

h2. Scope
* bullet points…

h2. Definition of Done
* …

h2. Acceptance Criteria
* Given… when… then…

h2. Test Scenarios
* …
```

No `h2. Estimate` or `h2. Time log` in description — use Story Points on the board.

---

## Projects & keys

| Key | Use |
|-----|-----|
| **FS** | Filmnet app work (Epics, Tasks, platform features) — **this repo** |
| **FMNT** | Anna sync project |
| **FSH**, **INFRA** | Also referenced in branch/commit key extraction |

Branch/commit keys: `FS-1234`, `FMNT-123`.

---

## Board

| Item | Value |
|------|--------|
| FS Scrum board | id **102** (`/rest/agile/1.0/board?projectKeyOrId=FS`) |
| Estimation field | Story Points (`customfield_10308`) |
| Epic board column | Epics show with linked tasks nested |

---

## Checklist for “create epic/task/subtask” requests

- [ ] **No Story** — use **Task** only (unless editing an existing Story)
- [ ] **Epic** only if Benji explicitly asked for one
- [ ] Confirm **Task vs Sub-task** (and Epic if requested) using decision tree above
- [ ] **Summary** follows unified pattern (`[KMP] Platform — Area — Outcome`; sub-tasks short)
- [ ] **Labels** use `app-*`, `platform-*`, `form-*`, `type-*`, `area-*` — not `team-*`
- [ ] Use project **FS** unless specified otherwise
- [ ] Write scope/DoD in **description** only
- [ ] Set **Story Points** via estimation API (`boardId=102`)
- [ ] Set **Epic Link** on children if Epic parent
- [ ] Set **assignee** explicitly (`benji` unless specified)
- [ ] Do **not** set reporter via API; do **not** use comments for metadata
- [ ] Transition status if requested (e.g. Ready For QA)
- [ ] Verify: `GET /issue/{key}?fields=summary,labels,issuetype,customfield_10102,customfield_10308,customfield_10104`

---

## Reference issues

**Live Streaming (Epic + platform Tasks)**

```
FS-2012  Epic   Live Streaming — Home & Category
├── FS-2055  Task  iOS — KMP
├── FS-2056  Task  Android Mobile
└── FS-2057  Task  Android TV
```

**KMP App Maintenance (Epic when requested + Tasks)**

```
FS-2088  Epic   KMP App Maintenance
├── FS-2059  Task  Android Home UI tests
│   └── FS-2060…2062  Sub-tasks
└── FS-2063  Task  iOS Home UI tests
    └── FS-2064…2065  Sub-tasks
```

Standalone **Task** (no epic): e.g. FS-2066 Android tablet layout (+ sub-tasks FS-2067…2070).

**Player feature tasks (cross-platform mobile)**

```
FS-2225  Task  [KMP] Mobile — Player — separate audio and subtitle controls
FS-2226  Task  [KMP] Mobile — Player — subtitle font size option
FS-2227  Task  [KMP] Mobile — Player — hide quality for offline playback
FS-2228  Task  [KMP] Mobile — Player — bottom-left chrome above progress bar
```

Labels: `app-kmp`, `platform-android`, `platform-ios`, `form-mobile`, `area-player`, `type-feature`.
