# HERMES agent dashboard — shared UI spec

**Layout and behavior** shared by Athena, Artemis, and Clio. **Colors and fonts are per-agent** — copy structure, swap theme tokens.

Reference implementations:

| Agent | Port | Notes |
|-------|------|-------|
| **Athena** | 8796 | Filmnet engineering · Jira/Sentry/MRs |
| **Artemis** | 8797 | Job hunt · scan/pipeline/reports |
| **Clio** | 8799 | Docs vault · graphify · Obsidian |

Stack: **FastAPI** + static `index.html` / `styles.css` / `app.js` (no bundler). Bind `127.0.0.1` only.

See also: [DASHBOARD.md](DASHBOARD.md) (API routes) · [NEW_AGENT_CHECKLIST.md](NEW_AGENT_CHECKLIST.md) §6

---

## 1. What must match (structure)

| Area | Required pattern | Do **not** invent |
|------|------------------|-------------------|
| Overview | `pulse-deck` (3 cards) + `overview-cards` + `overview-errors` | Custom `stat-grid` only on Overview |
| Agents | `agents-layout` → radar + `agents-grid` | Agent pills on Overview tab |
| Header | `topbar` → `token-usage` + `status-pill` + primary actions | Orphan status text |
| Tabs | `nav.tabs` + `section.panel` per tab | SPA router |
| Bootstrap | Single `GET /api/bootstrap` on load | 6+ parallel fetches on first paint |
| Chat | `chat-log` + meta line (`agent` · `route`) | Raw LLM dumps for structured data |

**Colors:** define your own `--accent`, glows, gradients. **Class names stay the same** so you can diff/copy CSS blocks between agents.

---

## 2. Page shell

```
┌─────────────────────────────────────────────────────────────┐
│  .bg-glow × 2 (fixed, blurred — agent-specific hues)        │
├─────────────────────────────────────────────────────────────┤
│  header.topbar                                              │
│    .brand (logo + h1 + .subtitle)                           │
│    .topbar-actions                                          │
│      #token-usage                                           │
│      #status-pill (.status-dot + #status-label)             │
│      primary .btn (sync / scan / …)                         │
├─────────────────────────────────────────────────────────────┤
│  nav#tabs.tabs                                              │
│    button[data-tab] + .tab-icon + optional .badge           │
├─────────────────────────────────────────────────────────────┤
│  main#panels.main                                           │
│    section#panel-{tab}.panel                                │
├─────────────────────────────────────────────────────────────┤
│  footer.footer (muted, centered)                            │
└─────────────────────────────────────────────────────────────┘
```

- **First tab:** `overview` (active on load).
- **Last tabs (order):** `agents` then `chat` (users expect mesh + chat at the end).
- Domain tabs go between Overview and Agents.

---

## 3. Overview tab (mandatory)

```html
<section id="panel-overview" class="panel active">
  <div class="pulse-deck" id="pulse-deck">
    <div class="deck-wrapper deck-wrapper--pulse">
      <article class="deck-card deck-card--pulse" id="deck-pulse"></article>
    </div>
    <div class="deck-wrapper deck-wrapper--{domain-a}">
      <div id="deck-{domain-a}" class="deck-card deck-card--{domain-a}"></div>
    </div>
    <div class="deck-wrapper deck-wrapper--{domain-b}">
      <div id="deck-{domain-b}" class="deck-card deck-card--{domain-b}"></div>
    </div>
  </div>
  <div class="cards" id="overview-cards"></div>
  <div id="overview-errors" class="alert hidden"></div>
</section>
```

### Pulse deck — three integration cards

| Card | Role | Examples |
|------|------|----------|
| **Pulse** (center-left, wider column) | Agent “hero” metrics + last run time | Athena: open FS / stale / approvals · Artemis: matched jobs · Clio: manifest / created / updated |
| **Domain A** | Primary integration | Jira · iOS track · Obsidian vault |
| **Domain B** | Secondary integration | Sentry · ML track · Graphify |

**Inner structure** (render in JS as `innerHTML`):

```
.deck-card__head
  .deck-icon
  .deck-card__meta → h2 + p
  .integration-status--ok|bad|idle   (optional)
  .hero-badges (optional)
.deck-metrics → .deck-metric × N
  .deck-metric__val (+ .accent | .warn)
  .deck-metric__lbl
.deck-card__note
```

JS: `renderIntegrationsHub()` fills `#deck-pulse`, `#deck-*`. Call from `renderOverview()`.

### Stat cards row

```html
<div class="cards" id="overview-cards"></div>
```

Render 4–6 cards:

```js
{ label: "…", value: "…", cls: "accent" | "warn" | "ok" | "" }
→ `<div class="card ${cls}"><div class="label">…</div><div class="value">…</div></div>`
```

Grid: `repeat(auto-fit, minmax(170px, 1fr))`, gap `1rem`.

### Errors

```html
<div id="overview-errors" class="alert hidden"></div>
```

Show when `overview.errors.length > 0`. Hide when empty.

---

## 4. Agents tab (mandatory)

```html
<section id="panel-agents" class="panel">
  <div class="panel-head">
    <h2>Agent mesh</h2>
    <p class="muted">…pipeline summary…</p>
  </div>
  <div class="agents-layout">
    <div class="agents-radar-wrap glass">
      <div class="radar-chart">
        <canvas id="agents-radar" width="320" height="320"></canvas>
        <div class="radar-labels" id="radar-labels"></div>
      </div>
      <div class="radar-legend" id="radar-legend"></div>
    </div>
    <div class="agents-grid" id="agents-grid"></div>
  </div>
</section>
```

| Piece | Spec |
|-------|------|
| Layout | CSS grid `minmax(280px, 380px) 1fr`, gap `1.25rem` |
| Radar | Canvas 320×320, DPR-aware; labels positioned on `#radar-labels` overlay |
| Last axis | Treat last radar label as “cloud” agent (`.radar-label--cloud`) |
| Stabilize | Fill polygon + vertex dots; legend under radar |
| Cards | `.agent-card` + `.agent-card--local \| --cloud \| --routing` |
| Card body | head (name + `.agent-status--online\|idle\|offline`), `.model`, `.role`, `.agent-metrics`, `.agent-detail` |

**Backend:** `GET /api/agents` → `{ agents: [...], radar: { labels, values } }`. Reuse `agent_status.py` pattern from Athena/Clio.

**On tab switch:** `requestAnimationFrame(() => drawAgentsRadar(state.agents?.radar))`.

**Do not** put the agent mesh on Overview — Overview is pulse + stat cards only.

---

## 5. Chat tab

```html
<section id="panel-chat" class="panel">
  <div class="panel-head">…</div>
  <div class="chat-log glass" id="chat-log"></div>
  <form id="chat-form" class="chat-form">…</form>
</section>
```

| Rule | Detail |
|------|--------|
| Meta line | `<span class="msg-meta"><strong>Agent</strong> · {agent} · {route}</span>` |
| History | Keep last 6–8 turns client-side |
| Fast paths | `sync`, `status`, `graph: …` — no Hermes |
| Structured replies | Graphify / scan results → **formatted markdown**, not CLI stdout |
| User bubble | `.msg.msg-user` align end |
| Bot bubble | `.msg.msg-bot` align start; use `.msg-body` + `renderMarkdown()` when reply has structure |

---

## 6. Domain tabs (pattern)

```html
<section id="panel-{name}" class="panel">
  <div class="panel-head">
    <h2>Title</h2>
    <p class="muted">One-line description</p>
  </div>
  <div class="toolbar">…filters / actions…</div>
  <div class="table-wrap glass">
    <table class="data-table">…</table>
  </div>
</section>
```

Optional: `panel-head.split` (title left, button right), `filter-pills`, `stack` for approval cards.

**Glass surfaces:** `.glass` = elevated panel (blur + border). Use on tables, chat, radar wrap — not on every div.

---

## 7. CSS — structural tokens (all agents)

Define in `:root` — **values** differ per agent; **names** should align:

```css
--bg, --bg-elevated, --surface, --border, --border-strong
--text, --muted
--ok, --warn, --bad          /* semantic status — can tune hue */
--radius, --radius-sm, --shadow
--font-body, --font-mono      /* display font optional */
```

### Layout primitives (copy class names verbatim)

| Class | Layout rule |
|-------|-------------|
| `.pulse-deck` | `grid 1.05fr 1fr 1fr`, gap `0.85rem`, `margin-bottom 1.25rem` |
| `.deck-wrapper` | `border-radius`, `border`, `box-shadow`, `overflow hidden` |
| `.deck-metrics` | `grid 2×2`, gap `0.35rem` |
| `.cards` | `auto-fit minmax(170px, 1fr)` |
| `.card` | padding ~`1.15rem`, top gradient bar `::before` |
| `.agents-layout` | see §4 |
| `.panel` | hidden by default; `.panel.active` shown |
| `.tabs button.active` | distinct from inactive |

### Responsive (shared breakpoints)

```css
@media (max-width: 960px) {
  .pulse-deck { grid-template-columns: 1fr; }
  .agents-layout { grid-template-columns: 1fr; }
}
```

### Graph / viz (if applicable)

- Fixed height on network canvas container (`height` + `max-height`, `overflow hidden`).
- Disable physics after stabilization — avoids resize feedback loops.
- `align-items: start` on split layouts beside scrollable refs.

---

## 8. JavaScript architecture

```js
const state = { health: {}, overview: {}, agents: {}, tokenUsage: {}, … };

async function refresh() {
  const data = await api("/api/bootstrap");
  applyBootstrap(data);
}

function applyBootstrap(data) {
  state.health = data.health || {};
  state.overview = data.overview || {};
  state.agents = data.agents || {};
  state.tokenUsage = data.tokenUsage || {};
  renderTokenUsage();
  renderOverview();      // pulse + cards + errors
  renderAgents();        // radar + grid
  // …domain renders…
  updateStatusPill();
}

function setTab(name) {
  // toggle .active on tabs + panels
  if (name === "agents") requestAnimationFrame(() => drawAgentsRadar(state.agents?.radar));
}
```

| Function | Purpose |
|----------|---------|
| `renderIntegrationsHub()` | Fill three pulse deck cards |
| `renderOverview()` | Cards + hub + errors |
| `renderTokenUsage()` | Header chips from `/api/token-usage` |
| `updateStatusPill()` | Live / Partial / Degraded / Offline |
| `api(path, { timeout })` | `fetch` wrapper; bootstrap 30–45s, health 8s |

Refresh: `setInterval(refresh, 60000)` after first load. Guard with `refreshInFlight` if needed.

Static cache bust: `styles.css?v=N` and `app.js?v=N` on each UI release.

### Kanban tab — live sync (required when `data-tab="kanban"`)

Agents with a **Kanban** tab must keep the board current without manual refresh. Reference: Clio `app.js` (`refreshKanban`).

| Requirement | Implementation |
|-------------|----------------|
| Bootstrap payload | `GET /api/bootstrap` includes `"kanban": …` (safe fallback if Hermes CLI unavailable) |
| Poll | `setInterval(() => refreshKanban(), 15000)` — 15s background poll |
| Change detection | `kanbanFingerprint()` + `applyKanbanData()` — re-render columns only when tasks change |
| Tab badge | `#badge-kanban` updates on every poll (even when Kanban tab inactive) |
| Tab focus | `visibilitychange` → `refreshKanban({ forceBoard: isKanbanTabActive() })` |
| User actions | After create / complete / kanban chat → `refreshKanban({ forceBoard: true })` |
| Sync / domain writes | After `/api/sync` or other routes that may touch tasks → refresh kanban |

```js
async function refreshKanban({ forceBoard = false, quiet = true } = {}) { … }
function applyKanbanData(data, { forceBoard = false } = {}) { … }
function renderKanban({ board = true } = {}) { … }  // badge/meta always; board optional
```

**Do not** load kanban only on tab switch — external Hermes CLI edits must appear within one poll interval.

**Column mapping (Hermes `ready`):** tasks with status `ready` or `review` go in a **Review** column (not In Progress). User clicks **Done** on the card to `complete` — do not auto-complete on `ready`.

Default columns: To Do · In Progress (`running`) · Review (`ready`, `review`) · Blocked · Done.

Enforced as **B12b** when `data-tab="kanban"` exists (`config/architecture-barricades.yaml` → `dashboard_ui_kanban`).

### Fleet Kanban (Iris)

Iris merges **all registry domain boards** into one kanban tab — not a single Hermes board. Reference: `Iris/src/dashboard/static/app.js`.

| Requirement | Iris implementation |
|-------------|---------------------|
| Poll interval | **5s** when Kanban tab active · **60s** when idle (`KANBAN_POLL_MS` / `KANBAN_POLL_IDLE_MS`) |
| API cache | `cache: "no-store"` on `/api/kanban` · cache-bust query param |
| Columns | To do · In progress · Blocked · Done (`done`, `archived`, `complete`) |
| Cards | Click to expand — animated detail panel, dispatch pill, agent dashboard link |
| Archived filter | Default hide — `GET /api/kanban?include_archived=false` |
| Show archived | Toolbar checkbox `#kanban-show-archived` · `localStorage` `iris-kanban-show-archived` |
| Meta line | `updated Xs ago · live 5s` when tab active |
| Change flash | `.kanban-board--flash` on fingerprint change |

Fleet dispatch cards show `iris_dispatch` enrichment from `iris.db` (id, status, completed_at).

Archive hygiene (tier-1, not UI): Iris hourly archives done dispatch cards older than `IRIS_DISPATCH_ARCHIVE_AFTER_DAYS` — see [IRIS.md](IRIS.md).

Domain agents (Athena, Clio, …) keep the **15s** poll from B12b on their **own** product board unless overridden.

---

## 9. API bootstrap contract

`GET /api/bootstrap` should return one JSON object:

```json
{
  "health": { "ok": true, … },
  "overview": { "last_sync": "…", "errors": [], … },
  "tokenUsage": { "agents": [ … ] },
  "agents": { "agents": [ … ], "radar": { "labels": [], "values": [] } },
  "kanban": { "tasks": [ … ], "total": 0, "board": "<slug>", … },
  …domain payloads…
}
```

Minimum for UI parity: `health`, `overview`, `tokenUsage`, `agents`.

When the dashboard has a Kanban tab, bootstrap **must** include `kanban` (use `_safe_kanban_stats()` — never fail bootstrap if CLI is down).

---

## 10. Enforcement (B12)

**Automated:** `./run.sh check-architecture` in any agent with `src/dashboard/static/index.html`.

Checker: `scripts/check_agent_architecture.py` · manifest: `config/architecture-barricades.yaml` → `dashboard_ui`.

Cursor agents must link `DASHBOARD_UI.md` in `.cursor/rules/<slug>.mdc`. Forge Cursor rule and `/forge-dashboard` skill document the same barricade.

---

## 11. New agent checklist (UI)

- [ ] `./run.sh architecture` passes B12 before ship
- [ ] Overview uses **pulse-deck + cards + alert** (not a custom stat grid on Overview)
- [ ] Agents tab uses **radar + agents-grid** (not Overview pills)
- [ ] `renderIntegrationsHub()` + `renderOverview()` match Athena/Artemis/Clio
- [ ] `drawAgentsRadar()` matches canvas behavior (DPR, labels, legend, cloud axis)
- [ ] Header: `token-usage` + `status-pill` + one primary action
- [ ] Chat shows `agent` · `route`; structured routes use markdown body
- [ ] `/api/bootstrap` single fetch on load
- [ ] Kanban tab (if present): `refreshKanban` poll + fingerprint + `visibilitychange` (B12b)
- [ ] Responsive: pulse + agents stack at 960px
- [ ] Theme: new colors only in `:root` — **no renames** of shared classes
- [ ] Compare side-by-side with Athena Overview + Agents before ship

---

## 12. Anti-patterns

| ❌ | ✅ |
|----|-----|
| Overview `stat-grid` instead of pulse deck | Pulse deck + `.cards` row |
| Agent pills on Overview | Full Agents tab |
| Raw graphify CLI in chat | `format_*_chat_reply()` + markdown |
| Flex-growing graph canvas | Fixed height + `overflow hidden` |
| Seven parallel GETs on load | `/api/bootstrap` |
| Kanban loads only on tab click | `refreshKanban` poll every 15s + bootstrap `kanban` |
| Renaming `.deck-metric` / `.agent-card` | Keep names; theme with CSS variables |
| Blocking LLM on cron routes | Python-only cron ([EFFICIENCY.md](EFFICIENCY.md)) |

---

## 13. Patterns to copy (not wholesale dashboard)

| Need | Source |
|------|--------|
| Scaffold shell | `./run.sh new-agent` — template ships compliant UI |
| Pulse + radar JS | `templates/agent-project/src/dashboard/static/app.js` or [agents/ATHENA.md](agents/ATHENA.md) |
| Structural CSS | Same template `styles.css` or Clio/Metis reference |
| `agent_status.py` | Template `src/integrations/agent_status.py` |

Trim domain tabs and pulse card **content** per agent; keep **skeleton** identical. B12 blocks drift.

---

## 14. Per-agent theme (colors only)

| Agent | Accent direction | Fonts |
|-------|------------------|-------|
| Athena | Filmnet rose + teal | Inter + FA |
| Artemis | Gold + violet | Inter |
| Clio | Gold + teal (scholarly) | Cormorant + DM Sans |

New agents: pick **two brand hues** + dark `--bg`. Do not change grid structure or component tree to match a palette.
