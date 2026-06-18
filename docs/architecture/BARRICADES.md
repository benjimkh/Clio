# Architecture barricades

**Enforced guardrails** for Clio (vendored from Hermes agent platform). See [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Automated checks

```bash
# From Clio repo root
./run.sh architecture
```

Exit code **0** = pass · **1** = fail (blocks CI / pre-ship).

Registry agents with `barricades: false` (e.g. legacy Anna) are skipped until migrated.

---

## Barricade rules

### B1 — One product profile

| ✓ Required | ✗ Forbidden |
|------------|-------------|
| Single `hermes_profile` in registry matching project slug | Multiple Hermes profiles per agent repo for workers |
| `AGENTS.md` states **one profile + inner pipeline** | Docs implying Greeter/Jira are `hermes profile list` entries |

### B2 — Required Forge modules

Every agent `requirements.txt` **must** include:

```
-e file:../modules/greeter
-e file:../modules/hermes-bridge
```

Domain modules (`jira-ops`, …) only when needed — register consumer in `registry.yaml`.

### B3 — Deterministic control plane

| ✓ Required | ✗ Forbidden |
|------------|-------------|
| `src/agents/orchestrator.py` with `chat_pipeline()` | LLM-only routing for known intents |
| `src/integrations/chat_scope.py` → `forge_greeter` | Inline scope regex only in dashboard |
| `knowledge/orchestrator/docs/routing.md` intent table | Empty routing doc at ship time |

### B4 — Hermes bridge wiring

| ✓ Required |
|------------|
| `src/integrations/hermes_chat.py` |
| `src/integrations/chat_routing.py` using `forge_hermes_bridge` |

Dashboard chat (when present) must use `resolve_dashboard_chat_route` — not raw Hermes for all messages.

### B5 — Greeter module profile

| ✓ Required |
|------------|
| `modules/greeter/profiles/<slug>/profile.yaml` |
| `scope/in-scope.regex` + `scope/out-of-scope.regex` |
| `knowledge/greeter/soul.md` + `docs/` |

### B6 — Agent table documentation

| ✓ Required |
|------------|
| `knowledge/<slug>/docs/agents.md` with L1/L2/L3 table |
| Link to `docs/architecture/ARCHITECTURE.md` in `AGENTS.md` or `docs/HERMES.md` |

### B7 — Cron = 0 LLM (tier 1)

| ✓ Required | ✗ Forbidden |
|------------|-------------|
| `run.sh` jobs documented as Python-only | `run_lmstudio` / `run_claude` in `src/jobs/` or `scripts/sync*.py` |
| EFFICIENCY.md pattern | Hourly LLM in launchd |

Checker greps `src/jobs/` and tier-1 scripts for `run_lmstudio|run_claude|hermes chat`.

### B8 — Writes gated

| ✓ Required when agent POSTs externally |
|----------------------------------------|
| `src/integrations/approvals.py` or documented Approvals tab |
| `AGENTS.md` non-negotiable: Approvals before POST/apply |

Athena, Artemis: required. Metis: N/A (read-only BI).

### B9 — Lean souls/skills

`./run.sh souls` must pass — souls < 35 lines, skills < 28 body lines ([SOULS.md](SOULS.md)).

### B10 — Cursor rule

`.cursor/rules/<slug>.mdc` must reference Forge `ARCHITECTURE.md`, `DASHBOARD_UI.md`, and one-profile model.

### B12 — Dashboard UI spec

When `src/dashboard/static/index.html` exists, `./run.sh architecture` enforces [DASHBOARD_UI.md](DASHBOARD_UI.md).

| ✓ Required | ✗ Forbidden |
|------------|-------------|
| `index.html`: `#pulse-deck`, `#overview-cards`, `#overview-errors`, `#panel-agents`, `#agents-radar`, `#agents-grid`, `#token-usage`, `#chat-log` | Overview `stat-grid` without `pulse-deck` |
| `app.js`: `drawAgentsRadar`, `renderAgents`, `/api/bootstrap`; pulse via `renderIntegrationsHub` or `#deck-pulse` | Agents mesh only on Overview |
| `app.js`: chat shows route (`msg-meta` or `agent-badge`) | Seven parallel GETs on load |
| `app.py`: `/api/bootstrap` + `get_agents_status` or `/api/agents` | |
| `src/integrations/agent_status.py` | |

Manifest: `config/architecture-barricades.yaml` → `dashboard_ui`.

### B12b — Kanban live sync

When `data-tab="kanban"` exists in `index.html`:

| ✓ Required | ✗ Forbidden |
|------------|-------------|
| `app.js`: `refreshKanban`, `applyKanbanData`, `kanbanFingerprint`, 15s `setInterval`, `visibilitychange` | Kanban fetch only on tab switch |
| `app.py`: bootstrap includes `"kanban":` (safe fallback) | Bootstrap fails when Hermes kanban CLI down |
| `#badge-kanban` updates on poll | Stale open-count on tab badge |

See [DASHBOARD_UI.md](DASHBOARD_UI.md) § Kanban live sync. Manifest: `dashboard_ui_kanban`.

### B13 — Pipeline-only internal kanban

For `reference_dashboard` agents and **Iris** (`fleet_control`).

| ✓ Required | ✗ Forbidden |
|------------|-------------|
| `hermes_kanban.py` + `kanban_ops.py` + `kanban_chat.py` | `kanban create:` in chat |
| `forge-kanban-pipeline` in requirements | `POST /api/kanban` manual create |
| Tasks from tier-1 jobs (`note_*_kanban`) | `btn-kanban-create` when Kanban tab exists |
| Chat handles `kanban` only when user says `kanban` | Cross-domain todos |

Manifest: `pipeline_kanban`.

---

## Scaffold vs production

| Check | `--scaffold` | default (production) |
|-------|--------------|------------------------|
| B1–B6, B9–B12 | ✓ | ✓ |
| B7 jobs scan | warn only | fail if LLM in tier-1 |
| B8 approvals | skip | fail if `jira: true` or `reference_dashboard` + writes |
| `src/dashboard/app.py` | optional | warn if missing |
| Routing table rows | ≥1 stub row | ≥2 intents documented |

---

## Fixing failures

| Error | Fix |
|-------|-----|
| Missing `hermes-bridge` in requirements | Add editable install line |
| No `orchestrator.py` | Use scaffold template or see `agents/ATHENA.md` routing pattern |
| B12 Dashboard UI | Read [DASHBOARD_UI.md](DASHBOARD_UI.md); copy template `static/` skeleton; run `/forge-dashboard` |
| B12b Kanban live sync | Add `refreshKanban` poll + bootstrap `kanban`; see Clio `app.js` reference |
| `stat-grid` on Overview | Replace with pulse-deck + overview-cards per B12 |
| AGENTS.md missing barricade phrase | Run `new-agent` template or add paragraph from [AGENT_TEMPLATE.md](AGENT_TEMPLATE.md) |
| Greeter profile missing | `./run.sh greeter-profile <slug>` |
| LLM in cron | Move to tier-2 Hermes cron or chat only |

---

## B11 — Hermes skills & tools (efficiency)

| ✓ Required |
|------------|
| `.no-bundled-skills` marker on profile |
| `0 builtin` in `hermes -p <slug> skills list` |
| No `web` / `browser` / `delegation` tools enabled |
| `skills` + `memory` + `terminal` enabled |

```bash
./run.sh check-hermes-efficiency [slug]
```

See [HERMES_SKILLS_TOOLS.md](HERMES_SKILLS_TOOLS.md). Run `./run.sh hermes-slim` after `setup --portal`.

## Integration points

| When | Command |
|------|---------|
| After `./run.sh new-agent` | Auto-runs `check-architecture --scaffold` |
| After `setup --portal` | `./run.sh hermes-slim` + `check-hermes-efficiency` |
| Before marking agent “ready” | `./run.sh architecture` in project |
| Clio CI / manual audit | `./run.sh architecture` from repo root |
| Cursor skill | `/forge-architecture` |

---

## Manifest

Machine-readable rules: [config/architecture-barricades.yaml](../config/architecture-barricades.yaml)

Validator: [scripts/check_agent_architecture.py](../scripts/check_agent_architecture.py)
