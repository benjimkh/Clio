# External agent API — communicating with Clio

Clio is the **canonical vault** for Filmnet knowledge. Other agents (AI-OPS intake, sentry, panel) must not read `vault/` files directly on disk.

## Quick reference

| Item | Value |
|------|--------|
| Default URL | `http://127.0.0.1:8799` |
| Health | `GET /api/ping` · `GET /api/health` |
| Search | `GET /api/vault/search?q=…&limit=…&agent=…` (keyword + **graphify** hybrid when graph built) |
| Access log | `GET /api/external/access-log?agent=filmnet-intake` — Clio **Overview → Intake ↔ Clio** · AI-OPS panel **`/v2/clio` → Intake access log** |
| Graph query | `POST /api/graphify/query` · body `{"question":"…","budget":800}` |
| Read doc | `GET /api/vault/doc?path=…` |
| Tree | `GET /api/vault/tree` |
| Model pin | `GET/POST /api/runtime/model-pin` |

Filmnet agents should use the **AI-OPS vault gateway** (per-agent cache + contract) — see [AI-OPS `docs/CLIO_VAULT_GATEWAY.md`](../../AI-OPS/docs/CLIO_VAULT_GATEWAY.md).

## HTTP contract (direct to Clio)

### Search

Hybrid ranker: tier-1 keyword scan of vault paths/bodies, merged with **graphify** graph traversal when `vault/graphify-out/graph.json` exists (`CLIO_VAULT_SEARCH_GRAPHIFY=1` default). AI-OPS intake and runtime retrieval use this endpoint — no separate graphify call needed.

```
GET /api/vault/search?q=deeplink+live&limit=10&agent=filmnet-intake
GET /api/vault/search?q=…&graphify=0          # keyword only (fast lane scans)
GET /api/vault/search?q=…&graphify=1&graphify_budget=400   # hybrid ranker
```

| Param | Values | Default |
|-------|--------|---------|
| `graphify` | `0` keyword only · `1` hybrid · omit = `CLIO_VAULT_SEARCH_GRAPHIFY` env | env (`1`) |
| `graphify_budget` | graphify CLI token budget (e.g. `400` for intake gap queries) | `800` in hybrid ranker |

Optional identity (for Clio access log):

| Param / header | Example |
|----------------|---------|
| `agent=` query | `filmnet-intake` |
| `X-Filmnet-Agent` | `filmnet-intake` |
| `X-Clio-Agent` | `filmnet-intake` |

AI-OPS gateway passes `agent` automatically on cache miss.

Response shape:

```json
{
  "query": "deeplink live",
  "count": 1,
  "search_mode": "hybrid",
  "graphify_used": true,
  "results": [
    {
      "vault_path": "Topics/live.md",
      "title": "Live",
      "snippet": "…",
      "team": "…",
      "topic": "…",
      "score": 12.0,
      "rank_sources": ["graphify", "vault_search"]
    }
  ]
}
```

### Read document

```
GET /api/vault/doc?path=Topics/live.md
```

Returns `vault_path`, `title`, `body` (full markdown).

### Failure behavior

- Offline / timeout → gateway returns empty results; **never invent** vault content
- 404 on doc read → surface error to operator; do not guess body text

## Intake flow (knowledge → task draft)

Intake is the first consumer. Before Hermes drafts `jira_draft.v1`:

1. `filmnet_agent.intake_clio.fetch_topic_chunks(message)` → top-K vault chunks via gateway
2. `render_topic_context_block` → `TOPIC CONTEXT` preamble in the intake prompt
3. Intake LLM uses vault facts (team, owners, terminology) to draft sharper Jira JSON

Audit:

```python
from filmnet_agent.intake_clio import build_intake_knowledge_context
audit = build_intake_knowledge_context(user_message)
```

Disable intake injection: `FILMNET_INTAKE_CLIO_CONTEXT=0`.

## Model provider (Settings)

Hermes profile **`clio`** is listed in the Filmnet panel **Settings → Provider Settings**.

When the operator pins **DeepSeek** (or any API provider) on `clio`:

- Clio synthesize/chat paths use **Hermes** with that profile
- Local Qwen 9B/14B (LM Studio) is **not** used for synth while pinned
- Panel POSTs to `POST /api/runtime/model-pin` on save (runtime override)
- Persistent pin: `~/.hermes/profiles/clio/config.yaml`

## Environment (AI-OPS side)

| Variable | Default | Meaning |
|----------|---------|---------|
| `CLIO_BASE_URL` | `http://127.0.0.1:8799` | Clio service |
| `FILMNET_VAULT_VIA_CLIO` | `1` | Route vault through Clio |
| `FILMNET_VAULT_CACHE_TTL` | `300` | Per-agent cache seconds |
| `FILMNET_INTAKE_CLIO_CONTEXT` | `1` | Inject TOPIC CONTEXT in intake |

## Business codebase vault (Clio-native)

Git repos are tier-1 scanned into Obsidian notes under `References/Business/`:

| Layer | Vault path | Config |
|-------|------------|--------|
| Backend | `Codebase/` | `config/backend_repos.yaml` |
| Frontend | `Frontend/` | `config/frontend_repos.yaml` |

Indexes: `Codebase-Index.md` · `Frontend-Codebase-Index.md`. Full refresh: `./run.sh codebase-sync` (clone + scan + graphify).

Notes follow [VAULT_STYLE.md](VAULT_STYLE.md) — frontmatter (`tags`, `categories`, `aliases`), wikilinks, minimal folders.

Graphify indexes the **full vault** corpus (`graphify_corpus: vault` in `config/vault_map.yaml`). Rebuild: `./run.sh graphify-update`.

## Contracts

- AI-OPS: `agent-contracts/filmnet-clio.yaml` (gateway SSOT)
- AI-OPS: `agent-contracts/filmnet-intake.yaml` (intake consumer)
- Clio scope: [knowledge/clio/docs/scope.md](../knowledge/clio/docs/scope.md)

## Do not

- Ask Clio to create or draft Jira tasks (out of scope — use intake)
- POST external APIs through Clio without Approvals
- Bypass the gateway cache on every call in production
