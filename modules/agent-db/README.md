# forge-agent-db

Per-agent SQLite: **domain glossary** + **memory notes**. Fleet dispatch DB stays on Iris (`iris.db`).

```python
from forge_agent_db import AgentStore

store = AgentStore("/path/to/data/athena.db", agent_id="athena")
store.init_db()
store.upsert_memory("jira", "FS hygiene", "Always link Sentry id in description")
store.upsert_glossary("en", "sentry regression", "Triage Sentry crash regression")
```

Tier-1 only — lookup/prune/maintenance without LLM.
