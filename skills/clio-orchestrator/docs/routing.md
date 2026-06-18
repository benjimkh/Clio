# Orchestrator routing (Clio)

Intent table: `knowledge/orchestrator/docs/routing.md`

Implementation: `src/agents/orchestrator.py` · dashboard routing: `src/integrations/chat_routing.py`

Fast paths (0 LLM): `sync` · `status` · graphify when graph exists · greeter static replies.
