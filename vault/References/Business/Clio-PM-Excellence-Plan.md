---
tags:
  - filmnet
  - business
  - clio
  - roadmap
categories:
  - references
  - business
aliases:
  - "Clio PM excellence plan"
  - "AI product manager roadmap"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: business
source_repo: clio
clio_mirror: false
status: active
---

# Clio PM excellence plan

Make Clio a **reliable AI Product Manager** for Filmnet — not just a KB search box. Grounded in full vault access ([[Filmnet-System-Map]] · [[Filmnet-Business-Overview]] · [[Filmnet-KB]]), the [product agent playbook](../Filmnet-KB/product-KB/agent-guidance/product-agent-playbook.md), and Clio barricades (Approvals before external POST · tier-1 cron = 0 LLM · deterministic routing).

## North star

For any feature or product question, Clio can **without hallucination**:

1. Describe what Filmnet does **today** on the right surfaces (Camila · Indra · KMP · Carla).
2. Name **backend repos** and capabilities involved ([[Codebase-Index]] · `codebase_features` route).
3. Compare to **competitors** where vault data exists ([[Competitor-Gap-Analysis]]).
4. Produce a **vault PRD** with capabilities, UX, AC, owners, risks, rollout.
5. **Stop and ask** when surface, payment, CDN, or admin ownership is unclear.
6. Hand off **approved** work to Athena — never bypass [[Approvals]].

**Runtime:** Clio uses **Qwen 9B / 14B** (LM Studio) and **budgeted Claude** — not the Cursor IDE dev agent. See [models.md](../../../knowledge/clio/docs/models.md).

## Current baseline (2026-06-15)

| Area | Status |
| --- | --- |
| KB + graphify | ✅ Full vault corpus |
| Backend repo facts | ✅ Tier-1 + optional 14B analyze |
| Casual repo follow-ups | ✅ Alias resolution (`ip locator` → iplocator) |
| Pronoun / detail follow-ups | ✅ History-aware `codebase_features` · `product_kb` |
| Consult / feature bake | ✅ PRD + wireframes + clarify flow |
| Playbook sections in PRD prompts | ✅ Impact · QA · rollback · metrics · stop-and-ask |
| Owners context in bake | ✅ `feature_owners` tier-1 snippet |
| Ops vs Consult UI discipline | ✅ Dashboard routing one-pager |
| Competitor / gap vault | ✅ Tier-2 Claude rebuild + learnings cache |
| Athena Jira handoff | ✅ Approvals-only drafts |
| Ops vs Consult discipline | ⚠️ Team habit — not enforced in UI |
| Delivery / outcome loop | ❌ No Jira read-back · no post-launch learnings template |
| PRD evidence citations | ⚠️ Prompt asks · not barricaded |
| Roadmap / prioritization | ❌ No quarterly vault anchor |

---

## Phase 1 — Workflow & vault hygiene (week 1)

**Goal:** Every PM question hits the right path; vault stays PM-ready.

### 1.1 Chat routing discipline

| Intent | Tab / prefix | Route |
| --- | --- | --- |
| Repo features · architecture facts | **Ops** | `codebase_features` · tier-1 vault |
| New feature · strategy · PRD | **Consult** | `consult_feature_bake` · retrieval + synth |
| Competitor / gap research | Consult or `./run.sh competitor-scan` | Vault learnings |
| Jira task drafts | Consult after PRD approval | Approvals → Athena |

**Deliverable:** ✅ Dashboard Consult/Ops panels — *Ops = know · Consult = decide* (2026-06-15).

### 1.2 Vault freshness cadence

Weekly tier-1 (0 LLM):

```bash
./run.sh sync-docs
./run.sh backend-scan --force
./run.sh backend-vault-enrich
./run.sh business-map --no-llm
```

Monthly or on major repo change:

```bash
./run.sh backend-analyze <group/name>   # 14B → Code-analyzed features
./run.sh competitor-scan                # Claude vault rebuild (budgeted)
```

**Success:** All 17 repos in [[Codebase-Index]] have substantive `Feature Titles` or `Code-analyzed features`; [[Filmnet-Site-*]] learnings present if consult references filmnet.ir.

### 1.3 Cache & synth guards

- ✅ Backend-repo questions skip synth cache.
- **Verify:** No `query_cache` hits for `how about <repo>` patterns in `data/audit/query.log`.

---

## Phase 2 — Playbook enforcement in Consult (week 2) — **in progress**

**Goal:** Baked PRDs match the product agent playbook structure and stop rules.

### 2.1 Prompt upgrades — ✅

Extend `knowledge/prompts/consult-feature-bake-system.md` and `feature-bake-system.md`:

- Impact classification (Low · Medium · High · Critical) — mandatory line in PRD.
- Rollback plan + rollout phases (default: phased MVP for High/Critical).
- QA plan (manual checklist — per playbook safe defaults).
- Observability / success metrics (1–3 measurable signals).
- **Stop and ask** block when: unknown surface · payment boundary unclear · privileged admin without audit policy.

### 2.2 Clarify gate alignment — ✅

Map `feature_clarify` questions to playbook priorities 1–10 (surface · actor · current vs desired · systems · non-goals · deadline · approval · QA).

**Success:** 3 sample features (e.g. [[shorts]]) produce PRDs with all mandatory sections; clarify fires when surface omitted.

### 2.3 Owners auto-fill — ✅

Pull names/teams from `teams-organization` / Filmnet-KB into PRD **Owners** section when retrieval finds a match; else `TBD — verify with product`.

**Deliverable:** `src/integrations/feature_owners.py` — `build_owners_context()` in bake retrieval.

---

## Phase 3 — Evidence chains (week 3) — **done**

**Goal:** No unsupported claims in Consult output — same bar as `codebase_features` for facts.

### 3.1 Citation barricade in Consult synth — ✅

After synth, tier-1 validator (`consult_evidence_lint.py`):

- Every **Affected backend repos** bullet must match a vault scan path or backend registry — else `_(unverified)_`.
- **Competitive context** without Competitor-Gap / Competitors/ retrieval → flagged unverified.
- **Current Filmnet UX** without Filmnet-Site / product-surfaces → “needs discovery” callout.

Wired into `feature_bake.py` post-synth.

### 3.2 PRD ↔ codebase linker — ✅

`prd_linker.py` → `suggest_prd_link_metadata()` writes frontmatter lists on vault save:

```yaml
backend_repos:
  - neptune/subscriptions
surfaces:
  - Camila
competitor_refs:
  - [[Competitor-Gap-Analysis]]
```

### 3.3 Model routing table (enforce in code) — ✅

`model_routing.py` — route → model table + `validate_route_model()` for health/audit checks.

---

## Phase 4 — Delivery & learning loop (weeks 4–5) — **next**

**Goal:** Clio tracks what shipped and what we learned — not only what we spec’d.

### 4.1 Roadmap anchor vault note

Create `References/Business/Roadmap.md`:

- Themes per quarter (e.g. Shorts · CDN efficiency · Subs growth).
- Now / Next / Later buckets.
- Consult bake reads this before recommending MVP scope.

### 4.2 Jira read-only mirror (optional integration)

- Athena or Jira API **read** epic status → `References/Business/Delivery/<epic-slug>.md` (tier-1 cron, 0 LLM).
- Dashboard or Consult: “What’s the status of Shorts epic?”

**Barricade:** Clio still never POSTs Jira — read-only.

### 4.3 Post-launch learning template

`vault/Templates/Feature launch retro.md` → `References/Business/Learnings/<feature>.md`:

- Shipped date · metrics vs PRD success signals · incidents · retro bullets.
- Consult references learnings when suggesting v2 scope.

---

## Phase 5 — Quality & consistency (week 6)

**Goal:** Cross-feature coherence and regression prevention.

### 5.1 PRD linter (tier-1)

On vault write to `Features/`:

- Duplicate surface claims vs existing PRDs.
- Entitlement rules conflict with product-KB / subscriptions docs.
- Missing AC count &lt; 3 → warn.

### 5.2 Consult regression suite — ✅ (initial)

`tests/test_pm_consult_fixtures.py` — golden questions:

- Repo feature question → `codebase_features`, not synth.
- Feature idea → Consult → sections present.
- “how about ip locator” after subscriptions → `filmnet-vod/iplocator`.

Run in CI or `./run.sh health`.

### 5.3 Dashboard PM pulse (optional UI)

Header chips: **Vault PRDs** · **Pending Approvals** · **Stale scans** (&gt;30d) — tier-1 counts from vault filesystem.

---

## Metrics

| Metric | Target |
| --- | --- |
| Repo feature questions on `codebase_features` | 100% |
| Consult PRDs with Owners + AC + rollout | 100% |
| PRDs with ≥1 backend repo citation | 90% |
| Synth cache hits on repo questions | 0 |
| Feature ideas without clarify when surface missing | 0% (clarify fires) |
| Post-launch learning notes within 30d of ship | Track per epic |

---

## Commands cheat sheet

```bash
# PM daily
./run.sh dashboard-open

# Knowledge hygiene (weekly)
./run.sh sync-docs && ./run.sh backend-scan --force && ./run.sh business-map --no-llm

# Deep repo dig (on demand)
./run.sh 14b-load
./run.sh backend-analyze neptune/subscriptions

# Competitive refresh (monthly / before major PRD)
./run.sh competitor-scan

# Feature → vault PRD
./run.sh feature-bake "Shorts like Instagram Reels"
# or Consult tab + natural language

# Ship handoff
# Consult: "create tasks for this epic" → Approvals → Athena
```

---

## Out of scope (barricades)

- Clio **never codes** Filmnet product (playbook hard rule).
- Clio **never POSTs Jira** — Athena after Approvals only.
- Tier-1 cron jobs remain **0 LLM**.
- No duplicate architecture prose — link `docs/architecture/CLIO_PIPELINE.md` · `BARRICADES.md`.

---

## Related

- [[README|Business intelligence index]]
- [[Competitor-Gap-Analysis]]
- [[Filmnet-System-Map]]
- [[Deprecated-Services-Map]]
- Product playbook: `References/Filmnet-KB/product-KB/agent-guidance/product-agent-playbook.md`
- Clio scope: `knowledge/clio/docs/scope.md`
