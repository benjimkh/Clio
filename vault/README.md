---
tags:
  - filmnet
  - guides
categories:
  - teams
  - general
aliases:
  - Clio vault home
created: 2026-06-10
cssclasses:
  - clio-native
clio_mirror: false
---

# Filmnet engineering vault

Local Obsidian vault for **Clio** — style per [How I use Obsidian — Steph Ango](https://stephango.com/vault) · [VAULT_STYLE.md](../docs/VAULT_STYLE.md).

**File over app.** Most vault-native notes live in the **root** of this folder. Navigate with wikilinks, backlinks, and Bases — not the file tree.

Clio repo docs: [OBSIDIAN.md](../docs/OBSIDIAN.md) · [OBSIDIAN_ALIGNMENT.md](../docs/OBSIDIAN_ALIGNMENT.md) · [KEYWORDS.md](../docs/KEYWORDS.md).

## Folders ([Steph Ango — folders](https://stephango.com/vault#folders-and-organization))

| Folder | Use |
|--------|-----|
| *(root)* | Notes you write — essays, journals, meetings |
| [[References/README|References]] | External things — tools, specs, people |
| [[References/Business/README|References/Business]] | Clio business intel — **17 backend scans**, system map, competitors (`./run.sh backend-scan`) |
| [[Clippings/README|Clippings]] | Articles and essays you did not write |
| [[Attachments/README|Attachments]] | Images, PDFs, media |
| [[Daily/README|Daily]] | `YYYY-MM-DD.md` link targets only |
| [[Categories/README|Categories]] | Bases overviews |
| [[Templates/README|Templates]] | Every new note starts here |
| `Filmnet/` | Tier-1 repo mirror only (`./run.sh sync-docs`) |

## Teams (Bases / mirror)

Mirrored docs carry `categories` + `team` — browse via [[Categories/README|Categories]] or Bases, not folder depth.

| Team | Mirror path |
|------|-------------|
| Mobile | `Filmnet/Mobile/` |
| Frontend | `Filmnet/Frontend/` |
| Backend | `Filmnet/Backend/` |
| QA | `Filmnet/QA/` |
| General | `Filmnet/General/` |
| Tech | `Filmnet/Tech/` |
| Infra | `Filmnet/Infra/` |
| DevOps | `Filmnet/DevOps/` |
| Archive | `Filmnet/Archive/` |
| Weeklies | `Filmnet/Weeklies/` |

## Commands

```bash
cd ~/Desktop/Develop/HERMES/Clio
./run.sh obsidian-init   # seed .obsidian + admin folders
./run.sh open-vault      # open in Obsidian
./run.sh sync-docs       # mirror Filmnet-KMP docs → Filmnet/
```

Config: `config/vault_map.yaml`
