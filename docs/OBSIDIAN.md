# Obsidian vault (Clio)

Clio’s [vault](../vault/README.md) follows [How I use Obsidian — Steph Ango](https://stephango.com/vault): YAML **properties**, **wikilinks** (first mention), **templates**, minimal folders, and safe `.obsidian/` layout.

Style guide: [VAULT_STYLE.md](VAULT_STYLE.md) · doc hub: [README.md](README.md) · keyword links: [KEYWORDS.md](KEYWORDS.md) · Help alignment: [OBSIDIAN_ALIGNMENT.md](OBSIDIAN_ALIGNMENT.md) · pipeline: [../docs/architecture/CLIO_PIPELINE.md](../docs/architecture/CLIO_PIPELINE.md).

## Quick start (Obsidian Help → Clio)

| Obsidian Help step | Clio |
|--------------------|------|
| [Download and install Obsidian](https://help.obsidian.md/Getting+started/Download+and+install+Obsidian) | Install Obsidian 1.4+ (1.12+ for CLI later) |
| [Create a vault](https://help.obsidian.md/Getting+started/Create+a+vault) | **Open folder as vault** → `Clio/vault/` |
| [Create your first note](https://help.obsidian.md/Getting+started/Create+your+first+note) | Vault **root** or a template from `Templates/` |
| [Link notes](https://help.obsidian.md/Linking+notes+and+files/Internal+links) | `[[README]]`, `[[Note#Section]]` — first mention per section |
| [Import notes](https://help.obsidian.md/Getting+started/Import+notes) | `./run.sh sync-docs` mirrors Filmnet-KMP `docs/**` → `Filmnet/` |
| [Sync your notes](https://help.obsidian.md/Obsidian+Sync/Introduction+to+Obsidian+Sync) | Local vault; git or Syncthing optional |

```bash
./run.sh obsidian-init   # seed .obsidian starter (safe, non-destructive)
./run.sh open-vault      # opens vault in Obsidian (runs init if needed)
./run.sh sync-docs       # tier-1 mirror + init
```

## Vault layout

Per [VAULT_STYLE.md](VAULT_STYLE.md) ([Steph Ango — folders](https://stephango.com/vault#folders-and-organization)):

```
vault/
  README.md              ← vault home
  *.md                   ← vault-native notes (root)
  Templates/             ← every new note starts from a template
  Attachments/           ← images, PDFs (attachmentFolderPath)
  Daily/                 ← YYYY-MM-DD.md link targets only
  Categories/            ← Bases overviews
  References/            ← external entities (vault-native)
  Clippings/             ← saved articles (vault-native)
  Notes/                 ← example notes (optional)
  .obsidian/             ← obsidian-init starter (non-destructive)
  Filmnet/               ← tier-1 mirror only (sync-docs paths)
    graphify-out/        ← excluded from search (userIgnoreFilters)
```

Navigate with **links and Bases**, not folder trees — see [VAULT_STYLE.md § Personal rules](VAULT_STYLE.md#personal-rules).

## Properties (frontmatter)

Synced and native notes use [Obsidian properties](https://help.obsidian.md/Editing+and+formatting/Properties) in YAML.

### Steph patterns (all notes)

| Property | Type | Purpose |
|----------|------|---------|
| `tags` | tags | Plural slugs: `guides`, `tests`, `filmnet` |
| `categories` | list | Primary navigation for Bases ([Steph](https://stephango.com/vault#properties-and-templates)) |
| `aliases` | list | Display title for wikilinks |
| `created` | date | `YYYY-MM-DD` |
| `published` | date | Clippings, external refs |
| `start` / `end` | date | Date ranges |
| `author` / `host` / `guests` | list | People |
| `genre` / `related` | list | Themes |
| `rating` | number | 1–7 scale — [VAULT_STYLE.md § Rating](VAULT_STYLE.md#rating-system) |
| `cssclasses` | list | Optional styling |

### Clio sync (mirrored notes only)

| Property | Type | Purpose |
|----------|------|---------|
| `team` | text | Mirror team slug |
| `topic` | text | Mirror topic slug |
| `source_repo` | text | Upstream repo id |
| `source_path` | text | Path in repo (`docs/…`) |
| `source_sha` | text | Content hash at sync |
| `synced_at` | datetime | ISO UTC sync time |
| `upstream_status` | text | `active` or `removed` |
| `clio_mirror` | checkbox | `true` for tier-1 mirrored notes |

Property types seeded in `.obsidian/types.json` via `./run.sh obsidian-init`.

**Clio rule:** sync only writes note bodies + properties. It does **not** overwrite your `.obsidian/` settings after init.

## Templates

Per [Templates plugin](https://help.obsidian.md/Plugins/Templates) and [VAULT_STYLE.md § Templates](VAULT_STYLE.md#templates):

| Template | File | Destination |
|----------|------|-------------|
| Vault-native | `Filmnet mirrored note.md` | Vault **root** |
| Weekly | `Weekly digest.md` | Root or `Filmnet/Weeklies/` |
| Reference | `Reference.md` | `References/` |
| Clipping | `Clipping.md` | `Clippings/` |
| Meeting | `Meeting.md` | Vault **root** |
| Daily link | `Daily link.md` | `Daily/YYYY-MM-DD.md` |

Enable **Templates** core plugin (on by default after `obsidian-init`). Set folder to `Templates` if Obsidian asks.

## Linking

Per [VAULT_STYLE.md § Links](VAULT_STYLE.md#links) and [Steph Ango — links](https://stephango.com/vault#links):

- **Wikilinks** enabled (`useMarkdownLinks: false`)
- **Link first mention** in each section; unresolved `[[links]]` are OK
- **Auto-update links** on rename (`alwaysUpdateLinks: true`)
- Root journal prose links to `References/`, `Clippings/`, and `Daily/YYYY-MM-DD` stubs

## Fractal journaling

Per [VAULT_STYLE.md § Fractal journaling](VAULT_STYLE.md#fractal-journaling-and-random-revisit):

- Unique-note hotkey → `YYYY-MM-DD HHmm` fragments in **root**
- Compile into weekly digests; link `[[YYYY-MM-DD]]` daily stubs
- Periodic random revisit via random-note hotkey + local graph

## Core plugins (Clio defaults)

After `obsidian-init`, these [core plugins](https://help.obsidian.md/Plugins/Core+plugins) are enabled:

File explorer, Search, Switcher, Graph, Backlinks, Outgoing links, Tags, Page preview, **Templates**, **Properties**, Outline, Bookmarks, Canvas.

Disabled by default: Daily notes, Sync (use Clio sync instead), Slides, Workspaces.

## Excluded paths

`graphify-out/` and caches are in **Settings → Files and links → Excluded files** via `userIgnoreFilters`.

## Git

- **Repos** (Filmnet-KMP, …) stay in their own remotes.
- **This vault** can become its own repo when ready.
- `vault/.gitignore` excludes volatile `.obsidian/workspace.json`, `graph.json`, `.trash/`.
- Commit `Templates/`, `README.md`, admin folders, and `Filmnet/**/*.md`; keep machine-specific UI state untracked.

## Data storage

Obsidian stores vault settings under `.obsidian/` ([How Obsidian stores data](https://help.obsidian.md/Files+and+folders/How+Obsidian+stores+data)). Clio seeds starter JSON from `config/obsidian/starter/` once; Obsidian may add more files on first open.

## Not in scope (use Obsidian directly)

| Obsidian Help area | Clio |
|--------------------|------|
| [Obsidian Sync](https://help.obsidian.md/Obsidian+Sync/Introduction+to+Obsidian+Sync) | Local vault |
| [Obsidian Publish](https://help.obsidian.md/Obsidian+Publish/Introduction+to+Obsidian+Publish) | Not configured |
| [Web Clipper](https://help.obsidian.md/Obsidian+Web+Clipper/Introduction+to+Obsidian+Web+Clipper) | Clip to `Clippings/` manually |
| [Community plugins](https://help.obsidian.md/Plugins/Community+plugins) | User choice |
| [Bases](https://help.obsidian.md/Bases/Introduction+to+Bases) | `categories` + `Categories/` ([VAULT_STYLE.md](VAULT_STYLE.md)) |

## Chat → vault-native note

Tier-2 writes from dashboard **Chat**:

```
vault: My title team=Mobile topic=player template=mirror

# Optional heading

Your raw markdown here…
```

Uses `vault/Templates/` + YAML properties (`clio_mirror: false`). See [../docs/architecture/CLIO_PIPELINE.md](../docs/architecture/CLIO_PIPELINE.md).

## Maintenance

1. After Obsidian major upgrade: skim [Obsidian Help](https://obsidian.md/help/) release notes.
2. Run `./run.sh obsidian-init` on new machines (merges `types.json` only).
3. One-time property upgrade on older mirrors: `./run.sh obsidian-refresh-properties`
4. Ongoing: `./run.sh sync-docs` updates frontmatter when upstream content changes.
5. Periodic **random revisit** per [VAULT_STYLE.md](VAULT_STYLE.md#fractal-journaling-and-random-revisit).

## See also

- [VAULT_STYLE.md](VAULT_STYLE.md) — Steph Ango vault rules
- [README.md](README.md) — Clio doc hub
- [KEYWORDS.md](KEYWORDS.md) — link rules for sync-docs, graphify, tier-1, …
- [OBSIDIAN_ALIGNMENT.md](OBSIDIAN_ALIGNMENT.md) — checklist vs Obsidian Help
- [HERMES.md](HERMES.md) — profile `clio`, Hermes vs dashboard
- [../docs/architecture/CLIO_PIPELINE.md](../docs/architecture/CLIO_PIPELINE.md) — pipeline, teams, kanban
- `config/vault_map.yaml` — repo → team mapping
