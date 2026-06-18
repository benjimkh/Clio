# Clio keyword linking

Use this table when writing **repo docs** (`docs/`, `README.md`, `AGENTS.md`, souls, skills). Link the **first mention** of each keyword in a section; repeat only when the reader would lose context.

**Repo docs** → markdown relative links (this file). **Vault notes** → wikilinks on **first mention** per [VAULT_STYLE.md](VAULT_STYLE.md) · [Steph Ango — links](https://stephango.com/vault#links).

## Rule

1. **First mention** in a heading section → link to the canonical doc below.
2. **Commands** → backtick the command; link the concept: `` [`sync-docs`](KEYWORDS.md#sync-docs) `` or `` [`./run.sh sync-docs`](../README.md#commands) ``.
3. **Architecture terms** → link into `docs/architecture/`; do not copy long architecture prose into Clio vault notes.
4. **Vault property names** → link to [OBSIDIAN.md § Properties](OBSIDIAN.md#properties-frontmatter) once per doc.
5. **Barricade IDs** (B12, B12b, B13) → [architecture/BARRICADES.md](architecture/BARRICADES.md).

## Keyword map

| Keyword | Link to | Notes |
|---------|---------|--------|
| **filmnet-knowledge** | [Anna FILMNET_KNOWLEDGE.md](../../Anna/docs/FILMNET_KNOWLEDGE.md) · `References/Filmnet-KB/` | Org/product KB mirror; optional `./run.sh sync-knowledge` |
| **sync-docs** | [CLIO_PIPELINE.md § Pipeline](architecture/CLIO_PIPELINE.md#pipeline-0-llm-daily) · [README § Commands](../README.md#commands) | Tier-1 mirror; 0 LLM |
| **graphify** | [CLIO_PIPELINE.md](architecture/CLIO_PIPELINE.md) · `src/integrations/graphify_bridge.py` | `graphify-update`; dashboard Graph tab |
| **vault** | [OBSIDIAN.md](OBSIDIAN.md) · [vault/README.md](../vault/README.md) | Local Obsidian folder `vault/` |
| **Obsidian** | [OBSIDIAN.md](OBSIDIAN.md) · [OBSIDIAN_ALIGNMENT.md](OBSIDIAN_ALIGNMENT.md) | Help alignment checklist |
| **properties** / **frontmatter** | [OBSIDIAN.md § Properties](OBSIDIAN.md#properties-frontmatter) | YAML on mirrored notes |
| **wikilinks** | [VAULT_STYLE.md § Links](VAULT_STYLE.md#links) | First mention; unresolved OK |
| **categories** | [VAULT_STYLE.md § Properties](VAULT_STYLE.md#properties-and-templates) | Bases navigation (list type) |
| **rating** | [VAULT_STYLE.md § Rating](VAULT_STYLE.md#rating-system) | 1–7 on reference notes |
| **templates** | [VAULT_STYLE.md § Templates](VAULT_STYLE.md#templates) | mirror · weekly · reference · clipping · meeting · daily |
| **tier-1** | [CLIO_PIPELINE.md § Pipeline](architecture/CLIO_PIPELINE.md#pipeline-0-llm-daily) | Cron/sync = 0 LLM |
| **tier-2** | [CLIO_PIPELINE.md § Chat](architecture/CLIO_PIPELINE.md#chat--tier-2-vault-native-writes-0-llm) | `vault:` writes, NL format |
| **kanban** | [CLIO_PIPELINE.md § Kanban](architecture/CLIO_PIPELINE.md#kanban-pipeline-only) · [DASHBOARD_UI.md](architecture/DASHBOARD_UI.md) | Pipeline-only; B12b live sync |
| **Hermes** / **profile `clio`** | [HERMES.md](HERMES.md) | One profile; inner agents not listed |
| **Greeter** / **Orchestrator** | [HERMES.md](HERMES.md) · [AGENTS.md](../AGENTS.md) | `modules/greeter` |
| **souls** / **skills** | [SOUL_GOVERNANCE.md](SOUL_GOVERNANCE.md) · [SOULS.md](architecture/SOULS.md) | Lean index + `docs/` |
| **barricades** / **architecture** | [BARRICADES.md](architecture/BARRICADES.md) | `./run.sh architecture` |
| **dashboard** | [DASHBOARD_UI.md](architecture/DASHBOARD_UI.md) · port **8799** | Tabs + Approvals |
| **Approvals** | [BARRICADES.md](architecture/BARRICADES.md) | External writes gated |
| **teams** | [CLIO_PIPELINE.md § Vault teams](architecture/CLIO_PIPELINE.md#vault-teams) | `Filmnet/{Team}/` folders |
| **Weeklies** | [CLIO_PIPELINE.md § Weeklies](architecture/CLIO_PIPELINE.md#weeklies) | `template=weekly` |
| **vault_map** | `config/vault_map.yaml` | Repo path rules |
| **clio_mirror** | [OBSIDIAN.md § Properties](OBSIDIAN.md#properties-frontmatter) | `true` = tier-1 mirror |
| **open-vault** / **obsidian-init** | [OBSIDIAN.md § Quick start](OBSIDIAN.md#quick-start-obsidian-help--clio) | `./run.sh` helpers |

### Anchor terms

Use these fragments when linking from other Clio docs: [sync-docs](#sync-docs) · [graphify](#graphify) · [vault](#vault) · [tier-1](#tier-1) · [kanban](#kanban) · [Hermes](#hermes) · [properties](#properties)

## sync-docs

Tier-1 mirror — [Clio pipeline.md § Pipeline](../docs/architecture/CLIO_PIPELINE.md#pipeline-0-llm-daily) · [`./run.sh sync-docs`](../README.md#commands).

## graphify

Knowledge graph — [Clio pipeline.md](../docs/architecture/CLIO_PIPELINE.md) · `./run.sh graphify-update` · dashboard Graph tab.

## vault

Local Obsidian folder — [OBSIDIAN.md](OBSIDIAN.md) · [vault/README.md](../vault/README.md).

## tier-1

0-LLM cron/sync — [Clio pipeline.md § Pipeline](../docs/architecture/CLIO_PIPELINE.md#pipeline-0-llm-daily). Contrast [tier-2](#tier-2).

## tier-2

Vault-native writes — [Clio pipeline.md § Chat](../docs/architecture/CLIO_PIPELINE.md#chat--tier-2-vault-native-writes-0-llm) · `vault:` command.

## kanban

Pipeline-only board — [Clio pipeline.md § Kanban](../docs/architecture/CLIO_PIPELINE.md#kanban-pipeline-only) · [DASHBOARD_UI.md](../docs/architecture/DASHBOARD_UI.md) (B12b).

## Hermes

Profile `clio` — [HERMES.md](HERMES.md). Inner agents are not separate profiles.

## properties

YAML frontmatter — [OBSIDIAN.md § Properties](OBSIDIAN.md#properties-frontmatter).

## See also

- [docs/README.md](README.md) — doc hub
- [CURSOR_RULES.md](architecture/CURSOR_RULES.md) — `.mdc` template (if present)
