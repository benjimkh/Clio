# Clio ↔ Obsidian Help alignment

Maps [Obsidian Help](https://obsidian.md/help/) sections to how Clio implements or defers them. Update this file when Obsidian Help or Clio vault behavior changes.

Doc hub: [README.md](README.md) · vault guide: [OBSIDIAN.md](OBSIDIAN.md) · keywords: [KEYWORDS.md](KEYWORDS.md) · agent pipeline: [../docs/architecture/CLIO_PIPELINE.md](../docs/architecture/CLIO_PIPELINE.md).

Legend: **Clio** = automated in vault/sync · **Docs** = documented in [OBSIDIAN.md](OBSIDIAN.md) · **User** = use Obsidian UI · **N/A** = not applicable to doc mirror

## Getting started

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| [Download and install Obsidian](https://help.obsidian.md/Getting+started/Download+and+install+Obsidian) | Docs | `./run.sh open-vault` |
| [Create a vault](https://help.obsidian.md/Getting+started/Create+a+vault) | Clio | Open `vault/` as folder vault |
| [Create your first note](https://help.obsidian.md/Getting+started/Create+your+first+note) | Clio | `README.md` + synced `Filmnet/**` |
| [Link notes](https://help.obsidian.md/Getting+started/Link+notes) | Clio | Wikilinks in templates; `alwaysUpdateLinks` |
| [Import notes](https://help.obsidian.md/Getting+started/Import+notes) | Clio | `./run.sh sync-docs` |
| [Sync your notes across devices](https://help.obsidian.md/Getting+started/Sync+your+notes+across+devices) | Docs | Local vault; git/Syncthing optional |
| [Update Obsidian](https://help.obsidian.md/Getting+started/Update+Obsidian) | User | Keep Obsidian current for properties/templates |
| [Glossary](https://help.obsidian.md/Getting+started/Glossary) | Docs | Vault, note, property terms match Help |

## User interface

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| [Ribbon](https://help.obsidian.md/User+interface/Ribbon) | User | Standard Obsidian |
| [Sidebar](https://help.obsidian.md/User+interface/Sidebar) | User | Backlinks/tags useful for `Filmnet/` |
| [Status bar](https://help.obsidian.md/User+interface/Status+bar) | User | — |
| [Workspace](https://help.obsidian.md/User+interface/Workspace) | User | `workspace.json` gitignored |
| [Hotkeys](https://help.obsidian.md/User+interface/Hotkeys) | User | `Cmd+;` for properties per Help |
| [Pop-out windows](https://help.obsidian.md/User+interface/Pop-out+windows) | User | — |

## Editing and formatting

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| [Properties](https://help.obsidian.md/Editing+and+formatting/Properties) | **Clio** | YAML on every synced note; `types.json` seeded |
| [Tags](https://help.obsidian.md/Editing+and+formatting/Tags) | **Clio** | `tags:` list property (not inline `#` in FM) |
| [Aliases](https://help.obsidian.md/Editing+and+formatting/Aliases) | **Clio** | Title alias from `source_path` stem |
| [Callouts](https://help.obsidian.md/Editing+and+formatting/Callouts) | User | Supported in note bodies from repos |
| [Lists](https://help.obsidian.md/Editing+and+formatting/Lists) | User | Preserved from upstream markdown |
| [Embeds](https://help.obsidian.md/Editing+and+formatting/Embed+files) | User | `![[file]]` works in vault-native notes |
| [HTML](https://help.obsidian.md/Editing+and+formatting/HTML+content) | User | — |
| [Views and editing mode](https://help.obsidian.md/Views+and+editing+mode/Editing+and+previewing+Markdown) | User | Edit templates in Source mode per Help |
| [Folding](https://help.obsidian.md/Editing+and+formatting/Folding) | User | — |
| [Multiple cursors](https://help.obsidian.md/Editing+and+formatting/Multiple+cursors) | User | — |
| [Format converter](https://help.obsidian.md/Plugins/Format+converter) | User | Optional for legacy `tag`/`alias` keys |

## Linking notes and files

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| [Internal links](https://help.obsidian.md/Linking+notes+and+files/Internal+links) | **Clio** | `useMarkdownLinks: false` in starter `app.json` |
| [Aliases](https://help.obsidian.md/Linking+notes+and+files/Aliases) | **Clio** | Property + search |
| [Embed files](https://help.obsidian.md/Linking+notes+and+files/Embed+files) | User | `Attachments/` folder created |
| [Drag and drop](https://help.obsidian.md/Linking+notes+and+files/Drag+and+drop) | User | Desktop Obsidian |

## Files and folders

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| [Accepted file formats](https://help.obsidian.md/Files+and+folders/Accepted+file+formats) | Clio | Sync: `.md` only (tier-1) |
| [How Obsidian stores data](https://help.obsidian.md/Files+and+folders/How+Obsidian+stores+data) | **Clio** | `.obsidian/` seeded; volatile files gitignored |
| [Manage notes](https://help.obsidian.md/Files+and+folders/Manage+notes) | User | Rename updates links if enabled |
| [Manage vaults](https://help.obsidian.md/Files+and+folders/Manage+vaults) | Docs | Single `vault/` per Clio install |

## Plugins (core)

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| [Core plugins](https://help.obsidian.md/Plugins/Core+plugins) | **Clio** | `core-plugins.json` starter |
| [Templates](https://help.obsidian.md/Plugins/Templates) | **Clio** | `vault/Templates/` + `templates.json` |
| [Graph view](https://help.obsidian.md/Plugins/Graph+view) | User | Complements Clio graphify dashboard tab |
| [Search](https://help.obsidian.md/Plugins/Search) | User | Property search: `[team:Mobile]` |
| [Backlinks](https://help.obsidian.md/Plugins/Backlinks) | User | — |
| [Outgoing links](https://help.obsidian.md/Plugins/Outgoing+links) | User | — |
| [Outline](https://help.obsidian.md/Plugins/Outline) | User | — |
| [Properties view](https://help.obsidian.md/Plugins/Properties+view) | User | All Clio properties visible |
| [Page preview](https://help.obsidian.md/Plugins/Page+preview) | Clio | Enabled in starter |
| [Bookmarks](https://help.obsidian.md/Plugins/Bookmarks) | User | Pin `README`, frequent docs |
| [Canvas](https://help.obsidian.md/Plugins/Canvas) | User | Optional architecture boards |
| [Daily notes](https://help.obsidian.md/Plugins/Daily+notes) | Docs | `Daily/YYYY-MM-DD.md` link stubs — prose in root ([VAULT_STYLE.md](VAULT_STYLE.md)) |
| [Community plugins](https://help.obsidian.md/Plugins/Community+plugins) | User | Not installed by Clio |

## Bases

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| [Introduction to Bases](https://help.obsidian.md/Bases/Introduction+to+Bases) | **Clio** | `categories` property + `Categories/` overviews ([VAULT_STYLE.md](VAULT_STYLE.md)) |
| [Rating / number properties](https://help.obsidian.md/Editing+and+formatting/Properties) | **Clio** | `rating` 1–7 on references ([VAULT_STYLE.md § Rating](VAULT_STYLE.md#rating-system)) |

## Obsidian Publish

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| Publish / permalinks / SEO properties | N/A | Not configured; Filmnet docs stay internal |

## Obsidian Sync

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| Sync service | N/A | Tier-1 `./run.sh sync-docs`; no Obsidian Sync |

## Obsidian Web Clipper

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| Web Clipper | User | Clip to `Clippings/` with [Clipping](../vault/Templates/Clipping.md) template |

## Extending Obsidian

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| [CSS snippets](https://help.obsidian.md/Extending+Obsidian/CSS+snippets) | User | `cssclasses: team-*` ready for snippets |
| [Obsidian CLI](https://help.obsidian.md/Extending+Obsidian/Obsidian+CLI) | Docs | Future: open vault via CLI |
| [Developer docs](https://docs.obsidian.md/) | N/A | Plugins not part of Clio core |

## Teams / Commercial / Licenses

| Help topic | Status | Clio behavior |
|------------|--------|---------------|
| Commercial license, Catalyst | User | Filmnet internal use |

## Steph Ango alignment

| Topic | Status | Clio behavior |
|-------|--------|---------------|
| [Personal rules](https://stephango.com/vault#personal-rules) | **Clio** | [VAULT_STYLE.md § Personal rules](VAULT_STYLE.md#personal-rules) |
| [Folders](https://stephango.com/vault#folders-and-organization) | **Clio** | Root + References · Clippings · Attachments · Daily · Templates · Categories |
| [Links](https://stephango.com/vault#links) | **Clio** | First mention; unresolved OK |
| [Fractal journaling](https://stephango.com/vault#fractal-journaling-and-random-revisit) | Docs | Unique note + weekly compile — [VAULT_STYLE.md](VAULT_STYLE.md) |
| [Properties](https://stephango.com/vault#properties-and-templates) | **Clio** | Templates + `types.json` |
| [Rating 1–7](https://stephango.com/vault#rating-system) | **Clio** | `rating` on Reference template |

## Clio-specific property reference (mirrored notes)

```yaml
---
tags:
  - filmnet
  - mobile
categories:
  - teams
  - mobile
  - deeplinking
aliases:
  - "DEEP LINKING"
created: 2026-06-10
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: deeplinking
source_repo: filmnet-kmp
source_path: docs/deeplinking/DEEP_LINKING.md
source_sha: abc…
synced_at: 2026-06-10T08:00:00+00:00
upstream_status: active
clio_mirror: true
---
```

Steph Ango alignment: [VAULT_STYLE.md](VAULT_STYLE.md) · [stephango.com/vault](https://stephango.com/vault).

## Maintenance

1. After Obsidian major upgrade: skim [Obsidian Help](https://obsidian.md/help/) release notes.
2. Run `./run.sh obsidian-init` on new machines (merges `types.json` only).
3. Re-sync properties on existing notes: `./run.sh sync-docs` (updates changed upstream files).

## See also

- [README.md](README.md) — doc hub
- [OBSIDIAN.md](OBSIDIAN.md) — quick start, properties, templates
- [HERMES.md](HERMES.md) — Hermes profile and modules
- [VAULT_STYLE.md](VAULT_STYLE.md) — Steph Ango vault rules
- [SOUL_GOVERNANCE.md](SOUL_GOVERNANCE.md) — lean souls/skills
