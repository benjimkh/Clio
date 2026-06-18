# Clio — repo docs → Obsidian vault (+ graphify)

Reference hub: [agents/INDEX.md](agents/INDEX.md) · UI: [DASHBOARD_UI.md](DASHBOARD_UI.md) · Cursor: [CURSOR_RULES.md](CURSOR_RULES.md) · Clio doc hub: [../../Clio/docs/README.md](../../Clio/docs/README.md) · keywords: [../../Clio/docs/KEYWORDS.md](../../Clio/docs/KEYWORDS.md)

**Agent** at `HERMES/Clio` — doc mirror, team-organized vault, graphify query. Port **8799**.

**Local vault:** `Clio/vault/` — open with `./run.sh open-vault`. Git the vault later; see [Clio/docs/OBSIDIAN.md](../../Clio/docs/OBSIDIAN.md) and [Clio/docs/OBSIDIAN_ALIGNMENT.md](../../Clio/docs/OBSIDIAN_ALIGNMENT.md).

Hermes profile: **`clio`** · one profile + inner pipeline (Greeter → Orchestrator → doc-fetch / vault-writer / graphify-bridge).

## Vault teams

Top-level folders under `{vault}/Filmnet/`:

| Team | Purpose |
|------|---------|
| **Mobile** | KMP, iOS, player, theme, … |
| **Frontend** | Web FE (future repos) |
| **Backend** | API / services (future repos) |
| **QA** | Testing, validation, manual scenarios |
| **General** | KB, product, features, guides |
| **Tech** | Architecture, standards |
| **Infra** | Infra runbooks (future) |
| **DevOps** | CI/CD, release (future) |
| **Archive** | Historical / deprecated repo docs |
| **Weeklies** | Weekly reports, status digests, sprint summaries |

Empty team folders (Frontend, Backend, Infra, DevOps) stay until those repos join.

### Weeklies

- **From repos:** paths like `docs/weeklies/**` or `docs/weekly/**` → `Filmnet/Weeklies/{topic}/`.
- **Vault-native:** Clio or tier-2 Hermes may create notes under `Filmnet/Weeklies/YYYY-Www/` (e.g. sync digest). Use frontmatter `team: Weeklies`.
- Same sync policy: **update/create only** — upstream delete → `upstream_status: removed`, never delete vault files.

## v1 test repo

- **Filmnet-KMP** only — see [config/clio-vault-map.example.yaml](../config/clio-vault-map.example.yaml).

## Pipeline (0 LLM daily)

```text
git diff → vault mirror → graphify update (if changed)
```

Query: `graphify query --budget N` · Chat: graph first · `remember:` → Hermes memory.

## Chat — tier-2 vault-native writes (0 LLM)

Paste or command — writes under `Filmnet/{Team}/{topic}/` with Obsidian properties (`clio_mirror: false`).

| Input | Example |
|-------|---------|
| `vault:` + metadata + body | `vault: Player notes team=Mobile topic=player` then markdown body |
| `template=weekly` | `vault: title=Digest team=Weeklies template=weekly` + sections |
| Natural | “convert this raw doc to obsidian format” + `# Title` and body |

Templates: `vault/Templates/` — mirror · weekly · reference · clipping · meeting · daily ([Clio/docs/VAULT_STYLE.md](../../Clio/docs/VAULT_STYLE.md))  
Chat `template=`: `mirror` (default) · `weekly` · `reference` · `clipping` · `meeting` · `daily`  
After write: note appears in **Vault** tab (manifest updated). Does **not** overwrite existing paths.

## Kanban (pipeline only)

**Not a user todo list.** Tasks are spawned by `./run.sh sync-docs` / graphify errors (`src/integrations/kanban_ops.py`) — e.g. `Sync docs: N errors` (assignee `sync`), `Graphify rebuild` (assignee `graphify`).

Dashboard **Kanban** tab · chat: `kanban list` · `kanban done t_…` · `kanban show t_…` — **no** `kanban create` (0 LLM).

**B12b live sync:** [DASHBOARD_UI.md](DASHBOARD_UI.md) § Kanban live sync.

Athena (`8796`) has a separate board under profile `athena` — boards are per-profile, not shared.

## Obsidian

Aligned with [Obsidian Help](https://obsidian.md/help/) — see [Clio/docs/OBSIDIAN.md](../../Clio/docs/OBSIDIAN.md), [OBSIDIAN_ALIGNMENT.md](../../Clio/docs/OBSIDIAN_ALIGNMENT.md), and [KEYWORDS.md](../../Clio/docs/KEYWORDS.md) (inner linking rules).

- **Properties:** `tags`, `aliases`, `cssclasses`, `team`, `topic`, `source_*`, `synced_at`, `upstream_status`, `clio_mirror`
- **Templates:** `vault/Templates/` (core Templates plugin)
- **Init:** `./run.sh obsidian-init` seeds `.obsidian/` starter (non-destructive); sync does not overwrite user settings
- **Excluded:** `graphify-out/**` from Obsidian search

Example config: [clio-vault-map.example.yaml](../config/clio-vault-map.example.yaml)
