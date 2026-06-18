# Clio keyword linking

Use this table when writing **repo docs** (`docs/`, `README.md`, `AGENTS.md`, souls, skills). Link the **first mention** of each keyword in a section; repeat only when the reader would lose context.

**Repo docs** → markdown relative links (this file). **Vault notes** → wikilinks on **first mention** per [VAULT_STYLE.md](VAULT_STYLE.md) · [Steph Ango — links](https://stephango.com/vault#links).

## Rule

1. **First mention** in a heading section → link to the canonical doc below.
2. **Commands** → backtick the command; link the concept: `` [`sync-docs`](KEYWORDS.md#sync-docs) `` or `` [`./run.sh sync-docs`](../README.md#commands) ``.
3. **Forge-wide terms** → link into `Forge/docs/`; do not copy long architecture prose into Clio.
4. **Vault property names** → link to [OBSIDIAN.md § Properties](OBSIDIAN.md#properties-frontmatter) once per doc.
5. **Barricade IDs** (B12, B12b, B13) → [../../Forge/docs/BARRICADES.md](../../Forge/docs/BARRICADES.md).

## Keyword map

| Keyword | Link to | Notes |
|---------|---------|--------|
| **filmnet-knowledge** | [Anna FILMNET_KNOWLEDGE.md](../../Anna/docs/FILMNET_KNOWLEDGE.md) · `References/Filmnet-KB/` | Org/product KB mirror; optional `./run.sh sync-knowledge` |
| **sync-docs** | [Forge CLIO.md § Pipeline](../../Forge/docs/CLIO.md#pipeline-0-llm-daily) · [README § Commands](../README.md#commands) | Tier-1 mirror; 0 LLM |
| **graphify** | [Forge CLIO.md](../../Forge/docs/CLIO.md) · `src/integrations/graphify_bridge.py` | `graphify-update`; dashboard Graph tab |
| **vault** | [OBSIDIAN.md](OBSIDIAN.md) · [vault/README.md](../vault/README.md) | Local Obsidian folder `vault/` |
| **Obsidian** | [OBSIDIAN.md](OBSIDIAN.md) · [OBSIDIAN_ALIGNMENT.md](OBSIDIAN_ALIGNMENT.md) | Help alignment checklist |
| **properties** / **frontmatter** | [OBSIDIAN.md § Properties](OBSIDIAN.md#properties-frontmatter) | YAML on mirrored notes |
| **wikilinks** | [VAULT_STYLE.md § Links](VAULT_STYLE.md#links) | First mention; unresolved OK |
| **categories** | [VAULT_STYLE.md § Properties](VAULT_STYLE.md#properties-and-templates) | Bases navigation (list type) |
| **rating** | [VAULT_STYLE.md § Rating](VAULT_STYLE.md#rating-system) | 1–7 on reference notes |
| **templates** | [VAULT_STYLE.md § Templates](VAULT_STYLE.md#templates) | mirror · weekly · reference · clipping · meeting · daily |
| **tier-1** | [Forge CLIO.md § Pipeline](../../Forge/docs/CLIO.md#pipeline-0-llm-daily) | Cron/sync = 0 LLM |
| **tier-2** | [Forge CLIO.md § Chat](../../Forge/docs/CLIO.md#chat--tier-2-vault-native-writes-0-llm) | `vault:` writes, NL format |
| **kanban** | [Forge CLIO.md § Kanban](../../Forge/docs/CLIO.md#kanban-pipeline-only) · [DASHBOARD_UI.md](../../Forge/docs/DASHBOARD_UI.md) | Pipeline-only; B12b live sync |
| **Hermes** / **profile `clio`** | [HERMES.md](HERMES.md) | One profile; inner agents not listed |
| **Greeter** / **Orchestrator** | [HERMES.md](HERMES.md) · [AGENTS.md](../AGENTS.md) | `Forge/modules/greeter` |
| **souls** / **skills** | [SOUL_GOVERNANCE.md](SOUL_GOVERNANCE.md) · [Forge SOULS.md](../../Forge/docs/SOULS.md) | Lean index + `docs/` |
| **barricades** / **architecture** | [Forge BARRICADES.md](../../Forge/docs/BARRICADES.md) | `./run.sh architecture` |
| **dashboard** | [Forge DASHBOARD_UI.md](../../Forge/docs/DASHBOARD_UI.md) · port **8799** | Tabs + Approvals |
| **Approvals** | [Forge BARRICADES.md](../../Forge/docs/BARRICADES.md) | External writes gated |
| **teams** | [Forge CLIO.md § Vault teams](../../Forge/docs/CLIO.md#vault-teams) | `Filmnet/{Team}/` folders |
| **Weeklies** | [Forge CLIO.md § Weeklies](../../Forge/docs/CLIO.md#weeklies) | `template=weekly` |
| **vault_map** | `config/vault_map.yaml` | Repo path rules |
| **clio_mirror** | [OBSIDIAN.md § Properties](OBSIDIAN.md#properties-frontmatter) | `true` = tier-1 mirror |
| **open-vault** / **obsidian-init** | [OBSIDIAN.md § Quick start](OBSIDIAN.md#quick-start-obsidian-help--clio) | `./run.sh` helpers |

### Anchor terms

Use these fragments when linking from other Clio docs: [sync-docs](#sync-docs) · [graphify](#graphify) · [vault](#vault) · [tier-1](#tier-1) · [kanban](#kanban) · [Hermes](#hermes) · [properties](#properties)

## sync-docs

Tier-1 mirror — [Forge CLIO.md § Pipeline](../../Forge/docs/CLIO.md#pipeline-0-llm-daily) · [`./run.sh sync-docs`](../README.md#commands).

## graphify

Knowledge graph — [Forge CLIO.md](../../Forge/docs/CLIO.md) · `./run.sh graphify-update` · dashboard Graph tab.

## vault

Local Obsidian folder — [OBSIDIAN.md](OBSIDIAN.md) · [vault/README.md](../vault/README.md).

## tier-1

0-LLM cron/sync — [Forge CLIO.md § Pipeline](../../Forge/docs/CLIO.md#pipeline-0-llm-daily). Contrast [tier-2](#tier-2).

## tier-2

Vault-native writes — [Forge CLIO.md § Chat](../../Forge/docs/CLIO.md#chat--tier-2-vault-native-writes-0-llm) · `vault:` command.

## kanban

Pipeline-only board — [Forge CLIO.md § Kanban](../../Forge/docs/CLIO.md#kanban-pipeline-only) · [DASHBOARD_UI.md](../../Forge/docs/DASHBOARD_UI.md) (B12b).

## Hermes

Profile `clio` — [HERMES.md](HERMES.md). Inner agents are not separate profiles.

## properties

YAML frontmatter — [OBSIDIAN.md § Properties](OBSIDIAN.md#properties-frontmatter).

## See also

- [docs/README.md](README.md) — doc hub
- [Forge CURSOR_RULES.md](../../Forge/docs/CURSOR_RULES.md) — `.mdc` template for all agents
