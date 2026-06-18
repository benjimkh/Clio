# Orchestrator — routing

Deterministic handlers in `src/agents/orchestrator.py`. Dashboard chat also routes via `chat_routing.py` → Hermes for general in-scope messages.

| Intent / route | Handler | LLM? |
|----------------|---------|------|
| `local` (greeting, help) | Greeter static replies | No |
| `refused` | Scope gate | No |
| `sync` | `sync_all()` — doc mirror + graphify | No |
| `status` | `sync_overview.json` cache | No |
| `graphify` | `graphify_chat` → graph query | No (graphify CLI) |
| `vault_write` | `vault_native` / convert pipeline | Qwen 14B for translate/review only |
| `remember` | Hermes memory | No |
| `kanban` | `kanban_chat` — list/done/show only (B13) | No |
| `hermes` | `hermes chat -q` when in scope | Hermes profile |
