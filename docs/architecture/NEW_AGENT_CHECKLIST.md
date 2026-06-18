# New agent checklist

Scaffold: `./run.sh new-agent <Name> [port] [purpose]`

**Read first:** [ARCHITECTURE.md](ARCHITECTURE.md) · [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md) · [BARRICADES.md](BARRICADES.md)

## 0. Architecture barricades (auto at scaffold)

- [ ] Scaffold runs `check-agent-architecture --scaffold`
- [ ] `hermes` CLI installed (`hermes --version`)
- [ ] **One** Hermes profile `~/.hermes/profiles/<slug>/` — not per sub-agent
- [ ] Greeter profile `modules/greeter/profiles/<slug>/` — edit scope + replies
- [ ] `requirements.txt` has `greeter` + `hermes-bridge`
- [ ] `src/agents/orchestrator.py` with `chat_pipeline()`
- [ ] `<slug> setup --portal` + `./run.sh hermes-slim` + `./run.sh hermes-efficiency` (B11)

## 1. Registry & naming

- [ ] [NAMING.md](NAMING.md) — folder = Mac app = deity name
- [ ] Scaffold auto-adds `registry.yaml` entry (verify `next_free_port`)

## 2. Identity (lean index only)

- [ ] `knowledge/<slug>/soul.md` + `docs/agents.md` (L1/L2/L3 table) + `scope.md` + `rules.md`
- [ ] `knowledge/greeter/` + `knowledge/orchestrator/docs/routing.md`
- [ ] `docs/SOUL_GOVERNANCE.md` — **no long prose in souls/skills**
- [ ] `./run.sh souls` passes

## 3. Prompts & tools

- [ ] LLM prompts → `knowledge/prompts/*.md` + `load_prompt()`
- [ ] Greeter prompt → `modules/greeter/profiles/<slug>/prompts/`
- [ ] **Never** huge strings in `.py` or YAML

## 4. Config

- [ ] `.env.example` — port var for dashboard
- [ ] `config/*.yaml` for domain (not secrets)

## 5. Runtime

- [ ] `run.sh` — hermes-sync, module-sync, souls, **architecture**
- [ ] Cron: **0 LLM** ([EFFICIENCY.md](EFFICIENCY.md))
- [ ] `src/integrations/approvals.py` if external writes

## 6. Dashboard (B12 enforced)

- [ ] Template includes `src/dashboard/` — `./run.sh dashboard-open` works after `pip install`
- [ ] [DASHBOARD_UI.md](DASHBOARD_UI.md) — pulse deck · overview cards · Agents tab · bootstrap
- [ ] **No** `stat-grid` on Overview — use `#pulse-deck` + `#overview-cards`
- [ ] `src/integrations/agent_status.py` + `agents` in `/api/bootstrap`
- [ ] `./run.sh architecture` passes B12 (not just “dashboard loads”)
- [ ] API routes per [DASHBOARD.md](DASHBOARD.md)
- [ ] **New colors only** in `:root` — keep class names
- [ ] Chat uses `chat_routing.py` + `hermes_chat.py` (Hermes bridge)
- [ ] Fleet agents: [AGENT_VARIANTS.md](AGENT_VARIANTS.md) · `--variant fleet`

## 7. Skills

- [ ] 4–8 skills — **SKILL.md = index**, detail in `skills/*/docs/`
- [ ] `./scripts/sync-skills.sh` → Cursor + Claude + Hermes

## 8. Cursor rule

- [ ] `.cursor/rules/<slug>.mdc` per [CURSOR_RULES.md](CURSOR_RULES.md) — `ARCHITECTURE.md` + `HERMES_SKILLS_TOOLS.md` + inner pipeline + disabled skills

## 9. Verify (mandatory before ship)

```bash
./run.sh architecture          # must PASS (no --scaffold)
./run.sh souls
./run.sh health
./run.sh hermes-sync
./run.sh hermes-efficiency
```

From Forge:

```bash
./run.sh check-architecture ../<Name>
```

## 10. Domain extras

- [ ] Filmnet Jira: symlink `filmnet-jira` skill from Athena
- [ ] BI: HAL sync like Metis
- [ ] Job hunt: scan cron like Artemis

## 11. Fleet dispatch receiver (domain agents in Iris roster)

If this agent receives Iris dispatches (`assign <slug> greeter: …`):

- [ ] `pip install -e file:modules/iris-dispatch` in `requirements.txt`
- [ ] `src/integrations/iris_dispatch_worker.py` → `process_iris_dispatches()`
- [ ] Call at end of tier-1 cron (see [modules/iris-dispatch/README.md](../modules/iris-dispatch/README.md) for entrypoints per agent)
- [ ] `.env.example`: `IRIS_DISPATCH_PROCESS_ENABLED=true` · `IRIS_DISPATCH_MAX_TASKS=2`
- [ ] Tests: `tests/test_iris_dispatch_worker.py` (mock `run_dispatch_worker`)

Iris control plane: [IRIS.md](IRIS.md) · markers must stay aligned with `forge_iris_dispatch.markers`.
