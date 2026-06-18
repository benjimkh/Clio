---
tags:
  - filmnet
  - backend
  - playback-analytics
categories:
  - teams
  - backend
  - playback-analytics
aliases:
  - "Playback & analytics"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: playback-analytics
source_repo: clio
source_path: backend-vault-docs/playback-analytics/README.md
source_sha: 9b04ace62db71bad2ece73b6a0b590bd27f6b21c552754365d9537224e61b2ad
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Playback & analytics

Watch history, continue-watching, geo/ISP context, and user-activity signals for product analytics and personalization.

## Filmnet journeys served

- Continue & library — history, bookmarks, profiles
- Geo / ISP hints for entitlement and CDN routing
- Activity events for ops and product

## Repositories

| Repo | Domain | Branch | Entrypoints | Vault scan |
| --- | --- | --- | --- | --- |
| `filmnet-vod/watchstat` | Watch history & resume | `develop` | `Program.cs`, `Program.cs` | [[filmnet-vod-watchstat]] · `References/Business/Codebase/filmnet-vod-watchstat.md` |
| `neptune/user-activity` | User activity & analytics | `develop` | `Program.cs`, `Program.cs` | [[neptune-user-activity]] · `References/Business/Codebase/neptune-user-activity.md` |
| `filmnet-vod/iplocator` | Geo / ISP context | `develop` | `Program.cs`, `Program.cs` | [[filmnet-vod-iplocator]] · `References/Business/Codebase/filmnet-vod-iplocator.md` |
| `filmnet-vod/iplocator-panel` | — | — | — | `References/Business/Codebase/filmnet-vod-iplocator-panel.md` _(scan pending)_ |
| `neptune/ga4worker` | — | — | — | `References/Business/Codebase/neptune-ga4worker.md` _(scan pending)_ |

## Related

- [[../root/README|Backend hub]]
- [[../architecture/Product-Model-Backend]]
- [[Filmnet-System-Map]]
