# Clio architecture — Hermes profiles & inner agents

> Vendored reference doc (`docs/architecture/`). Clio is a standalone repo; run `./run.sh architecture` from this root.

**Canonical contract** for Athena, Artemis, Metis, Anna, and new agents.

| Companion | Content |
|-----------|---------|
| [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md) | **Mermaid infographics** — layers, routing, scaffold flow |
| [BARRICADES.md](BARRICADES.md) | **Enforced checks** — `./run.sh check-architecture` |

Based on 2025–2026 production guidance: [Anthropic](https://www.anthropic.com/research/building-effective-agents), [OpenAI](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/), deterministic orchestration research.

---

## One sentence

**One Hermes profile per product**, **Python router for known intents**, **Forge modules as narrow workers**, **frontier model only when needed**, **dashboard Approvals before irreversible writes**.

---

## What `hermes profile list` shows

| Listed | Not listed |
|--------|------------|
| **Products:** `athena`, `artemis`, `metis`, `anna`, `default` | **Pipeline roles:** Greeter, Jira ops, Sentry fetch, Orchestrator |
| **Module dev harness:** `forge-greeter` (optional test profile) | **Cron jobs**, **Claude CLI subprocess**, **dashboard tabs** |

`hermes profile list` = **installable runtimes** (CLI alias, gateway, memory, skills sync). Inner chat agents are **roles inside one profile**, implemented as Python + Forge packages — not sibling Hermes products.

---

## Layer model

```text
┌─────────────────────────────────────────────────────────────┐
│  L1  Hermes profile <slug>     (product shell)              │
│      CLI · gateway · MEMORY · skills · tier-2 cron          │
│      ~/.hermes/profiles/<slug>/                             │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│  L2  Control plane            (deterministic — 0 LLM)       │
│      Greeter scope gate → intent → route → audit            │
│      orchestrator.py · chat_routing.py · chat_scope.py      │
└─────────────────────────────────────────────────────────────┘
          │              │              │
┌─────────┴──┐  ┌────────┴────────┐  ┌─┴────────────────────┐
│ L3 Workers │  │ L3 Python jobs  │  │ L3 Frontier          │
│ Forge mods │  │ tier-1 cron     │  │ Claude Code CLI      │
│ + Qwen 9B  │  │ JSON cache      │  │ Hermes -q (general)  │
└────────────┘  └─────────────────┘  └──────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│  L4  Stochastic–deterministic boundary                    │
│      LLM drafts · Python/cache reads · Approvals POST/apply │
└─────────────────────────────────────────────────────────────┘
```

**Rule:** LLMs **propose**; code **commits**. Jira POST, job apply, and similar side effects go through dashboard **Approvals** (or explicit human confirm).

---

## Patterns (use in order)

| # | Pattern | Forge implementation |
|---|---------|-------------------|
| 1 | **Routing** | Greeter intent → `orchestrator.py` handler |
| 2 | **Prompt chaining** | Claude triage → draft → Approvals |
| 3 | **Parallel fan-out** | (future) independent Jira + Sentry fetch |
| 4 | **Hermes delegation** | Frontier sessions only — **not** slim Qwen 9B |
| 5 | **Evaluator loop** | Diagnostic analyze tab (dashboard) |

Prefer **#1 + #2**. Do not default to LLM-chosen routing for known ops (`FS-1234`, `kanban list`, job scan).

---

## Forge modules (= workers, not products)

| Module | Package | Consumers | Hermes profile? |
|--------|---------|-----------|-----------------|
| Greeter | `forge_greeter` | All agents | Dev only: `forge-greeter` |
| Hermes bridge | `forge_hermes_bridge` | Anna, Athena, Artemis, Metis | No — library |
| Jira ops | `forge_jira_ops` | Athena | Optional dev: `forge-jira-ops` |
| Sentry fetch | `forge_sentry_fetch` | Athena | Optional dev profile |
| Diag fetch | `forge_diag_fetch` | Athena | Optional dev profile |
| Iris dispatch | `forge_iris_dispatch` | Athena, Clio, Metis, Artemis, Seshat | No — library + Iris archive |

Install: `pip install -e file:modules/<name>`. Per-agent behavior: `modules/greeter/profiles/<slug>/`.

Fleet control plane (Iris): [IRIS.md](IRIS.md) · dispatch closed loop via `[Iris]` kanban markers + `iris.db` reconcile.

Details: [MODULES.md](MODULES.md)

---

## Per-agent shape

```text
HERMES/<Name>/
  knowledge/<slug>/soul.md      # project identity (synced → Hermes SOUL)
  knowledge/greeter/              # greeter pointer + docs
  knowledge/orchestrator/         # routing rules (Python)
  knowledge/prompts/              # LLM system prompts (code-loaded)
  skills/                         # slash skills → Hermes forge/<slug>/
  src/agents/orchestrator.py      # deterministic router
  src/integrations/hermes_chat.py # thin forge_hermes_bridge wrapper
  src/dashboard/                  # tabs, Approvals, tier-1 cron
```

**Athena** adds domain fetch modules + Diagnostics/Sentry/Jira/Kanban tabs. **Artemis** adds job pipeline Claude agents. **Metis** adds KPI/brief local handlers. Same skeleton.

---

## When to add another Hermes profile

| Situation | Action |
|-----------|--------|
| New product (new purpose, gateway, memory) | `./run.sh new-agent` → new profile |
| New chat specialist inside existing product | Forge module + `src/agents/*.py` |
| Debug prompts in isolation | `install-module-profile.sh forge-<module>` |
| Complex open-ended chat on frontier model | Enable `delegation` on **parent** only |
| Separate Telegram bot / compliance zone | New product profile — not inner worker |

---

## Anti-patterns

- One Hermes profile per Greeter/Jira/Sentry worker in production
- LLM picks next agent every turn for fixed intents
- Re-enable `delegation` on slim Qwen 9B (context overflow)
- Tier-1 cron with LLM tokens
- Two write paths (Hermes auto-POST + dashboard) without Approvals owner
- Copying Filmnet-KMP implementation skills into assistant repos

---

## Barricades (enforced)

```bash
./run.sh check-architecture [path] [--scaffold]
```

Rules B1–B10 in [BARRICADES.md](BARRICADES.md) · manifest: [config/architecture-barricades.yaml](../config/architecture-barricades.yaml)

**New agents must pass** `./run.sh architecture` (production mode) before ship.

## References

| Doc | Topic |
|-----|-------|
| [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md) | Visual diagrams |
| [BARRICADES.md](BARRICADES.md) | Guardrails |
| [AGENT_TEMPLATE.md](AGENT_TEMPLATE.md) | Scaffold |
| [MODULES.md](MODULES.md) | Package registry |
| [HERMES_AGENT.md](HERMES_AGENT.md) | Runtime split |
| [HERMES_AGENT_BEST_PRACTICES.md](HERMES_AGENT_BEST_PRACTICES.md) | Setup, cron, security |
| [SOULS.md](SOULS.md) | Lean souls/skills |
| Athena `docs/kb/multi-agent-architecture.md` | Research + Athena mapping |

Parent: [../README.md](../README.md)
