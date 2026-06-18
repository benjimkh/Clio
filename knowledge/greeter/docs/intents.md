# Greeter — intents

Scope gate via `forge_greeter` (`profiles/clio/`). Fast paths in `orchestrator.py` before Hermes.

| User wants | Intent / route | Handler |
|------------|----------------|---------|
| Greeting | `greeting` | Greeter static |
| Help | `help` | Greeter static |
| Out of scope | `refused` | Static refusal |
| Sync docs | `sync` | Orchestrator → `sync_all` |
| Sync status | `status` | Orchestrator → cache |
| Doc question | `graphify` | Graph query (when graph built) |
| Vault write / convert | `vault_write` | Vault pipeline |
| Kanban | `kanban` | Pipeline board only — no create (B13) |
| Remember | `remember` | Hermes memory |
| General in-scope | `hermes` | Hermes `-q` |
