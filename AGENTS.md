# Clio — agent rules

**One Hermes profile `clio`** (product shell) + inner pipeline. Inner agents are **not** listed in `hermes profile list`. Docs: [docs/README.md](docs/README.md) · Architecture: [docs/architecture/ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md) · Pipeline: [docs/architecture/CLIO_PIPELINE.md](docs/architecture/CLIO_PIPELINE.md).

**Hermes** = primary runtime (CLI, gateway, memory). **Dashboard** = tabs, tier-1 cron, Approvals.

## Chat agents (inner pipeline)

| Agent | Source |
|-------|--------|
| Greeter | `modules/greeter` · `modules/greeter/profiles/clio/` |
| Orchestrator | `orchestrator.py` · `knowledge/orchestrator/` |
| Hermes bridge | `modules/hermes-bridge` · `hermes_chat.py` |

Add domain workers as `modules/*` + `src/agents/*.py` when needed.

## Skills

Slash-only — see `skills/README.md`. After edits: `./scripts/sync-skills.sh`

## Non-negotiable

1. **Lean souls/skills** — index + `docs/` only ([docs/SOUL_GOVERNANCE.md](docs/SOUL_GOVERNANCE.md))
2. **Cron = 0 LLM** — tier-1 Python only
3. **Deterministic routing** — orchestrator for known intents
4. **Approvals** before external POST/API writes (local vault OK — see [knowledge/clio/docs/rules.md](knowledge/clio/docs/rules.md))
5. **Prompts** in `knowledge/prompts/` — not Python strings
6. **Disabled skills:** other agents' domain skills
7. **Clio's brain** — Qwen 9B/14B (LM Studio) + budgeted Claude for tier-3; **not** the Cursor IDE agent — [knowledge/clio/docs/models.md](knowledge/clio/docs/models.md)

## Hermes

| Item | Value |
|------|-------|
| Profile | `clio` → `~/.hermes/profiles/clio/` |
| Modules | `greeter`, `hermes-bridge` in `requirements.txt` |
| Sync | `./run.sh hermes-sync` (re-applies slim) |
| Slim | `./run.sh hermes-slim` — Clio skills only; tools: skills · memory · terminal |

Portal bundled skills **disabled**. [docs/architecture/HERMES_SKILLS_TOOLS.md](docs/architecture/HERMES_SKILLS_TOOLS.md)

See [docs/HERMES.md](docs/HERMES.md) · [docs/KEYWORDS.md](docs/KEYWORDS.md) (link rules) · Agent table: `knowledge/clio/docs/agents.md`

## Commands

```bash
./run.sh dashboard
./run.sh health
./run.sh souls
./run.sh hermes-chat
./run.sh module-sync
./run.sh hermes-slim
./run.sh hermes-efficiency
./scripts/sync-skills.sh
```
