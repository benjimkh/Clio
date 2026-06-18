# Clio + Hermes

**One Hermes profile `clio`** — product shell only. Inner agents (Greeter, Orchestrator, workers) are **not** separate profiles.

Doc hub: [README.md](README.md) · keywords: [KEYWORDS.md](KEYWORDS.md) · agent rules: [../AGENTS.md](../AGENTS.md) · vault: [OBSIDIAN.md](OBSIDIAN.md).

- Architecture: [../docs/architecture/ARCHITECTURE.md](../docs/architecture/ARCHITECTURE.md)
- Clio pipeline: [../docs/architecture/CLIO_PIPELINE.md](../docs/architecture/CLIO_PIPELINE.md)
- Diagrams: [../docs/architecture/ARCHITECTURE_DIAGRAMS.md](../docs/architecture/ARCHITECTURE_DIAGRAMS.md)
- Barricades: [../docs/architecture/BARRICADES.md](../docs/architecture/BARRICADES.md)
- Dashboard UI: [../docs/architecture/DASHBOARD_UI.md](../docs/architecture/DASHBOARD_UI.md)

## Setup

```bash
./run.sh hermes-install
clio setup --portal
./run.sh hermes-slim          # if Qwen 9B context exceeded
./run.sh hermes-sync
./run.sh architecture
```

## Runtime split

| Hermes (L1 primary) | Dashboard (secondary) |
|---------------------|------------------------|
| CLI / gateway / chat | Domain tabs |
| Memory, MCP | Tier-1 0-token cron |
| Tier-2 NL cron | Approvals gate |

**Clio's LLM stack** (not Cursor): **Qwen 9B** (consult/synth) · **Qwen 14B** (backend analyze) · **Claude** (budgeted tier-3). Details: [knowledge/clio/docs/models.md](../knowledge/clio/docs/models.md).

## Modules (required)

- `../modules/greeter` — scope + intent
- `../modules/hermes-bridge` — dashboard ↔ `hermes chat -q`

Profile YAML: `../modules/greeter/profiles/clio/`

Slim: [../docs/architecture/HERMES_SKILLS_TOOLS.md](../docs/architecture/HERMES_SKILLS_TOOLS.md) · `./run.sh hermes-slim` after portal setup

## See also

- [SOUL_GOVERNANCE.md](SOUL_GOVERNANCE.md) — soul/skill limits
- [OBSIDIAN.md](OBSIDIAN.md) — vault and sync-docs
- [../docs/architecture/CLIO_PIPELINE.md](../docs/architecture/CLIO_PIPELINE.md) — tier-1 sync, graphify, kanban
