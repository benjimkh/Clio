# Vault style guide

Clio’s vault follows [How I use Obsidian — Steph Ango](https://stephango.com/vault): **file over app**, bottom-up note-taking, heavy **internal links**, **templates + properties**, and written **rules** that collapse future decisions.

Doc hub: [README.md](README.md) · Obsidian setup: [OBSIDIAN.md](OBSIDIAN.md) · keyword links: [KEYWORDS.md](KEYWORDS.md).

## Vault template

1. Open Obsidian → **Open folder as vault** → `Clio/vault/`.
2. Run `./run.sh obsidian-init` once (seeds `.obsidian/`, property types, admin folders).
3. Start at [vault home](../vault/README.md) or pick a template in `vault/Templates/`.

## Theme and related tools

Optional — same stack Steph recommends:

| Tool | Use in Clio vault |
|------|-------------------|
| [Minimal](https://github.com/kepano/obsidian-minimal) + Flexoki | Theme (user choice) |
| [Obsidian Web Clipper](https://obsidian.md/clipper) | Save articles → `Clippings/` ([Clipping](../vault/Templates/Clipping.md) template) |
| [Obsidian Sync](https://obsidian.md/sync) | Not configured — local vault; git or Syncthing optional |
| [Obsidian Bases](https://help.obsidian.md/Bases/Introduction+to+Bases) | Views on `categories`, `tags`, `rating`, `created` — start from `Categories/` |
| Obsidian Maps | Optional for location properties in reference notes |

Clio adds **graphify** (`./run.sh graphify-update`) and **sync-docs** for tier-1 repo mirror — see [OBSIDIAN.md](OBSIDIAN.md).

## Personal rules

Rules for every note in this vault (from [Steph Ango — personal rules](https://stephango.com/vault#personal-rules)):

| Rule | Clio |
|------|------|
| Avoid splitting content into multiple vaults | One `vault/` per Clio install |
| Avoid folders for organization | Navigate with links, quick switcher, backlinks — not the file tree |
| Avoid non-standard Markdown | Standard Markdown only; no HTML blocks in bodies |
| Always pluralize categories and tags | `tags: [guides, tests]` not `guide`; plural category slugs |
| Use internal links profusely | Wikilink `[[Note]]` on **first mention** in each section |
| Use `YYYY-MM-DD` dates everywhere | `created`, `published`, `start`, `end`, daily filenames |
| Use the 7-point scale for ratings | Integer `rating` 1–7 on reference notes — see [Rating system](#rating-system) |
| Keep a single to-do list per week | One weekly digest per ISO week — [Weekly digest](../vault/Templates/Weekly%20digest.md) |

Choose rules that feel comfortable; this guide is the vault’s style contract.

## Folders and organization

Per [Steph Ango — folders and organization](https://stephango.com/vault#folders-and-organization):

- **Very few folders.** No nested sub-folders for human filing.
- **Most notes live in the vault root** — vault-native essays, evergreen notes, meeting summaries you write here.
- **Primary organization = `categories` property** — Bases overviews in `Categories/`, not folder trees.
- **Do not use the file explorer for navigation** — quick switcher, backlinks, graph, links within notes.

```
vault/
  README.md                 ← vault home
  *.md                      ← vault-native notes (root) — things you write
  Templates/                ← admin — every new note starts here
  Attachments/              ← admin — images, audio, video, PDFs
  Daily/                    ← admin — YYYY-MM-DD.md link targets only (no prose)
  Categories/               ← Bases overviews per category (not note storage)
  References/               ← external things — tools, specs, people, repos
  Clippings/                ← things others wrote — essays and articles
  Notes/                    ← example / starter notes (optional)
  Filmnet/                  ← tier-1 mirror only (sync-docs) — see below
```

| Folder | Purpose |
|--------|---------|
| **Root** | Notes you authored or that relate directly to your work — link profusely |
| **References/** | Things outside your world — named by title: `Tool name.md`, `Person name.md` |
| **Clippings/** | Saved articles and essays you did not write |
| **Attachments/** | Media — never inline binary in git (`attachmentFolderPath`) |
| **Daily/** | `YYYY-MM-DD.md` — link targets only; journal prose lives in root notes |
| **Templates/** | Shell for every new note |
| **Categories/** | Top-level Bases overviews (e.g. `[[Categories/Mobile]]`) |

### Tier-1 mirror (`Filmnet/`)

**sync-docs** writes upstream repo docs to `Filmnet/{Team}/{topic}/` per `config/vault_map.yaml`. This path is **sync infrastructure**, not an invitation to nest folders by hand.

- **Navigate mirrored docs** with `categories`, `tags`, Bases, and wikilinks — same as root notes.
- **Do not add nested sub-folders** under team paths when editing manually.
- **Vault-native** notes belong in **root**, `References/`, or `Clippings/` — not under `Filmnet/` unless mirroring a repo path.

## Links

Per [Steph Ango — links](https://stephango.com/vault#links):

- Link the **first mention** of each concept in a section.
- **Unresolved links are intentional** — breadcrumbs for future notes.
- Journal-style root notes catalog events and connections:

```markdown
Shipped [[PLAYER_TESTS]] after [[2026-06-10]] standup with [[QA team]].
The spec lives in [[References/Filmnet KMP]]; background reading in [[Clippings/Obsidian file over app]].
```

- Reference entities link from root prose → `References/`.
- Clippings link from root prose → `Clippings/`.
- Repo **docs** (outside vault) keep markdown relative links per [KEYWORDS.md](KEYWORDS.md).

Settings: wikilinks enabled (`useMarkdownLinks: false`), auto-update on rename (`alwaysUpdateLinks: true`) — see [OBSIDIAN.md](OBSIDIAN.md).

## Fractal journaling and random revisit

Per [Steph Ango — fractal journaling](https://stephango.com/vault#fractal-journaling-and-random-revisit):

**Fractal journaling**

- Use Obsidian’s **unique note** hotkey for passing thoughts — prefix `YYYY-MM-DD HHmm` (+ optional title).
- Review fragments every few days; compile into weeklies ([Weekly digest](../vault/Templates/Weekly%20digest.md)).
- Review weeklies monthly; review monthly reviews yearly.
- Link daily stubs: `[[2026-06-10]]` in root journal entries — prose stays in root, not in `Daily/`.

**Random revisit**

- Every few months: **random note** hotkey + local graph at shallow depth.
- Revisit old ideas, add missing links, fix formatting against this guide.

Clio does not automate these — maintenance is part of understanding your own patterns.

## Properties and templates

Per [Steph Ango — properties and templates](https://stephango.com/vault#properties-and-templates):

Almost every note starts from a template in `vault/Templates/`. Capture reusable metadata:

| Group | Properties | Type |
|-------|------------|------|
| **Dates** | `created`, `published`, `start`, `end` | date (`YYYY-MM-DD`) |
| **People** | `author`, `director`, `host`, `guests` | list |
| **Themes** | `categories`, `tags`, `genre`, `related` | list |
| **Locations** | `city`, `neighborhood`, `coordinates` | text / list |
| **Ratings** | `rating` | number (1–7) |

**Property rules**

- Names and values **reusable across categories** — e.g. `genre` shared by books, films, tools.
- Templates **composable** — e.g. Person + Author on the same note.
- **Short names** — `start` not `start-date`.
- Default to **list** type when a property might hold more than one value.

Types seeded in `.obsidian/types.json` via `./run.sh obsidian-init`.

### Clio sync properties (mirrored notes only)

Tier-1 mirror adds provenance — do not add these to vault-native root notes unless converting a mirror:

| Property | Type | Purpose |
|----------|------|---------|
| `source_repo` | text | Upstream repo id |
| `source_path` | text | Path in repo |
| `source_sha` | text | Content hash at sync |
| `synced_at` | datetime | Last sync (ISO UTC) |
| `upstream_status` | text | `active` or `removed` |
| `clio_mirror` | checkbox | `true` = tier-1 mirror |
| `team` | text | Mirror team slug |
| `topic` | text | Mirror topic slug |

## Templates

| Template | File | Destination |
|----------|------|-------------|
| Vault-native (default) | `Filmnet mirrored note.md` | Vault **root** |
| Weekly | `Weekly digest.md` | Vault **root** or `Filmnet/Weeklies/` |
| Reference | `Reference.md` | `References/` — title as filename |
| Clipping | `Clipping.md` | `Clippings/` |
| Meeting | `Meeting.md` | Vault **root** |
| Daily link | `Daily link.md` | `Daily/YYYY-MM-DD.md` (empty link target) |

Chat / convert: `template=mirror|weekly|reference|clipping|meeting|daily`

## Rating system

Per [Steph Ango — rating system](https://stephango.com/vault#rating-system) — integer **1–7** on reference notes:

| Score | Meaning |
|-------|---------|
| **7** | Perfect — must try, life-changing |
| **6** | Excellent — worth repeating |
| **5** | Good — enjoyable, don’t go out of your way |
| **4** | Passable — works in a pinch |
| **3** | Bad — avoid if you can |
| **2** | Atrocious — actively avoid |
| **1** | Evil — life-changing in a bad way |

Why 7? More granularity at the top than 4 or 5; less noise than 10.

## Bases

Use [Obsidian Bases](https://help.obsidian.md/Bases/Introduction+to+Bases) on `categories`, `tags`, `rating`, `created`, `genre`. Start from `Categories/` — e.g. `[[Categories/Mobile]]`.

## Publishing

Not configured for this vault — internal Filmnet engineering docs. Steph’s [publishing flow](https://stephango.com/vault#publishing-to-the-web) uses a separate site vault; Clio stays local.

## See also

- [OBSIDIAN.md](OBSIDIAN.md) — init, plugins, sync-docs
- [OBSIDIAN_ALIGNMENT.md](OBSIDIAN_ALIGNMENT.md) — Obsidian Help checklist
- [../docs/architecture/CLIO_PIPELINE.md](../docs/architecture/CLIO_PIPELINE.md) — tier-2 `vault:` writes
- [Steph Ango — How I use Obsidian](https://stephango.com/vault)
