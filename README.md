# Clio — Filmnet docs → Obsidian + graphify

**Clio** mirrors repo documentation into a **local Obsidian vault**, then builds a **graphify** knowledge graph for queries. Tier-1 sync uses **0 LLM tokens**. **Standalone repo** — no sibling Forge checkout required (`modules/` vendored in-tree).

**Hermes profile `clio`** · Dashboard **http://127.0.0.1:8799** · Docs: [docs/README.md](docs/README.md) · Architecture: [docs/architecture/CLIO_PIPELINE.md](docs/architecture/CLIO_PIPELINE.md)

## Quick start

```bash
cp .env.example .env
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt   # graphify CLI
./run.sh hermes-install
./run.sh sync-docs                    # Filmnet-KMP docs → vault/
./run.sh graphify-update              # optional if sync skipped graph
./run.sh dashboard-open               # UI: Overview · Repos · Graph · Chat
./run.sh open-vault                   # Obsidian
./run.sh health
```

Mac app: `./run.sh build-mac-app` → `/Applications/Clio.app` (sync + vault + dashboard on launch).

## Commands

| Command | Role |
|---------|------|
| `./run.sh sync-docs` | Mirror `docs/**/*.md` + optional Filmnet KB → `vault/` (manifest in `data/cache/`) |
| `./run.sh sync-knowledge` | Clone/pull `filmnet-knowledge` (needs `KNOWLEDGE_REPO_URL`) |
| `./run.sh graphify-update` | `graphify update` on vault corpus (`graphify_corpus: vault`) |
| `./run.sh dashboard` | FastAPI dashboard on port 8799 |
| `./run.sh obsidian-init` | Seed `.obsidian` starter (properties, templates, plugins) |
| `./run.sh open-vault` | Init + open `vault/` in Obsidian |

## Layout

| Path | Role |
|------|------|
| `vault/` | Local Obsidian vault (`Filmnet/{Team}/…`) |
| `config/vault_map.yaml` | Repo paths, team rules, `mark_stale` on upstream delete |
| `data/cache/doc_manifest.json` | Sync manifest (sha256, vault paths) |
| `src/integrations/doc_sync.py` | Tier-1 sync (0 LLM) |
| `src/integrations/graphify_bridge.py` | graphify update + budget query |
| `src/dashboard/` | Web UI |
| `modules/` | Vendored greeter, hermes-bridge, graphify-bridge, kanban, agent-db, iris-dispatch |

See [docs/README.md](docs/README.md) · [docs/OBSIDIAN.md](docs/OBSIDIAN.md) · Help map: [docs/OBSIDIAN_ALIGNMENT.md](docs/OBSIDIAN_ALIGNMENT.md) · keyword links: [docs/KEYWORDS.md](docs/KEYWORDS.md).

## Chat

Dashboard chat fast paths (no Hermes): `sync`, `status`, `graph: <question>`. General doc questions route to graphify or Hermes per scope.
