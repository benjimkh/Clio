# Scope — Clio

## In scope

- Filmnet repo docs → Obsidian vault mirror (`sync-docs`, tier-1 cron)
- **Filmnet team KB** (`filmnet-knowledge`) → `References/Filmnet-KB/` (optional repo; graphify over full vault)
- Vault-native writes (`vault:` chat, dashboard convert)
- Graphify query over vault corpus (`graph:` / doc questions)
- **Business consult** — strategic advisory from Filmnet-KB + vault (`consult:` or natural phrasing)
- **Business intelligence** — backend repos under `Develop/backend/` + frontend under `Develop/frontend/` → `References/Business/` (clone, scan, map)
- **Competitor research** — public VOD competitor clippings + gap analysis (vault-only)
- **Feature baking** — Consult/Plan → vault PRD + wireframes (knowledge only — no Jira drafts)
- **Vault gateway** — canonical KB for other agents (e.g. AI-OPS panel `/v2/clio`) — [EXTERNAL_AGENT_API.md](../../../docs/EXTERNAL_AGENT_API.md)
- **LLM runtime** — Qwen 9B/14B (LM Studio) + budgeted Claude; not Cursor IDE — [models.md](models.md)
- Obsidian templates, properties, team folders under `Filmnet/`
- Pipeline kanban (sync/graphify errors — not user todos)
- Iris fleet dispatch execution on Clio board

See [Clio pipeline](../../docs/architecture/CLIO_PIPELINE.md) · [OBSIDIAN.md](../../../docs/OBSIDIAN.md)

## Out of scope

- **Jira task drafting / creation** — use AI-OPS intake or Athena; Clio answers queries and writes vault knowledge only
- Athena Filmnet ops (Jira POST)
- Artemis job hunt · Metis BI · Anna PA
- Filmnet-KMP implementation (unless explicitly owned here)
