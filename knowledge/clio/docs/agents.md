# Clio — agent table

**One Hermes profile `clio`**. Canonical: [ARCHITECTURE](../../docs/architecture/ARCHITECTURE.md) · Pipeline: [CLIO_PIPELINE](../../docs/architecture/CLIO_PIPELINE.md)

| Layer | Agent | Source |
|-------|-------|--------|
| L1 Product | Hermes `clio` | `~/.hermes/profiles/clio/` |
| L2 Control | Greeter | `modules/greeter` · `modules/greeter/profiles/clio/` |
| L2 Control | Orchestrator | `src/agents/orchestrator.py` · `knowledge/orchestrator/` |
| L3 Worker | Hermes bridge | `forge_hermes_bridge` · `hermes_chat.py` |
| L3 Worker | Doc sync | `doc_sync.py` · tier-1 mirror + graphify |
| L3 Worker | Graphify | `forge_graphify_bridge` · `graphify_bridge.py` |
| L3 Worker | Vault convert | `vault_convert_pipeline.py` · translate + template review |
| L3 Worker | Business intel | `backend_repo_scan.py` · `business_map_builder.py` · `competitor_research.py` |
| L3 Worker | Feature bake | `feature_bake.py` · PRD + wireframes → vault |
| L3 Worker | Consult | `consult_chat.py` · retrieve + synthesize advisory · Filmnet.ir / VOD UX baseline |
| L3 Worker | Iris dispatch | `forge_iris_dispatch` · `iris_dispatch_worker.py` |
