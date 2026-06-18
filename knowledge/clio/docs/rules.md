# Rules — Clio

1. Cron jobs: **0 LLM tokens** ([Forge EFFICIENCY](../../../Forge/docs/EFFICIENCY.md))
2. **Local vault writes** — orchestrator / convert / `vault:` chat (no Approvals tab; B8 N/A for local-only)
3. **External POST/API** (if added) — Approvals tab only
4. Off-topic chat: refuse before frontier models
5. Secrets: `.env` only
6. Kanban: pipeline-only — no `kanban create` in chat (B13)
