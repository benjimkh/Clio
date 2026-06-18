# Clio modules

Vendored Python packages (formerly under Forge `modules/`). Installed editable via `requirements.txt`:

| Module | Package | Role |
|--------|---------|------|
| `greeter/` | `forge_greeter` | Scope gate + greeter runtime |
| `hermes-bridge/` | `forge_hermes_bridge` | Dashboard ↔ Hermes CLI |
| `graphify-bridge/` | `forge_graphify_bridge` | Graphify CLI wrapper |
| `kanban-pipeline/` | `forge_kanban_pipeline` | Pipeline-only kanban chat |
| `agent-db/` | `forge_agent_db` | Agent memory store |
| `iris-dispatch/` | `forge_iris_dispatch` | Fleet dispatch worker |

Clio greeter profile: `modules/greeter/profiles/clio/`

Hermes helpers: `scripts/hermes/` (install, sync, slim, efficiency).

No sibling **Forge** repo required — clone this repo only.
