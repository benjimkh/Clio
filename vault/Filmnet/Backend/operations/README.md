---
tags:
  - filmnet
  - backend
  - operations
categories:
  - teams
  - backend
  - operations
aliases:
  - "Ops & admin tooling"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: operations
source_repo: clio
source_path: backend-vault-docs/operations/README.md
source_sha: d4ead5a7c8b45749c637157b1330404952673c9ed64eeb491266fc972fd43fa0
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Ops & admin tooling

Internal admin tooling, VOD ops utilities, and support automation used by engineering and operations — not end-user surfaces.

## Filmnet journeys served

- VOD admin & reporting (`filmnet-vod/filmnetvodtools`)
- Automation bots tied to catalog/API (`filmnet-vod/filmnet-bot`)

## Repositories

| Repo | Domain | Branch | Entrypoints | Vault scan |
| --- | --- | --- | --- | --- |
| `filmnet-vod/filmnetvodtools` | VOD admin & tooling | `develop` | `Program.cs`, `Program.cs` | [[filmnet-vod-filmnetvodtools]] · `References/Business/Codebase/filmnet-vod-filmnetvodtools.md` |
| `filmnet-vod/filmnet-bot` | Bot / automation | `develop` | `Program.cs` | [[filmnet-vod-filmnet-bot]] · `References/Business/Codebase/filmnet-vod-filmnet-bot.md` |
| `filmnet-vod/bulkactions` | — | — | — | `References/Business/Codebase/filmnet-vod-bulkactions.md` _(scan pending)_ |
| `filmnet-vod/admin-panel` | — | — | — | `References/Business/Codebase/filmnet-vod-admin-panel.md` _(scan pending)_ |
| `scrat/indra` | — | — | — | `References/Business/Codebase/scrat-indra.md` _(scan pending)_ |

## Related

- [[../root/README|Backend hub]]
- [[../architecture/Product-Model-Backend]]
- [[Filmnet-System-Map]]
