---
tags:
  - filmnet
  - backend
  - integrations
categories:
  - teams
  - backend
  - integrations
aliases:
  - "Integrations & notifications"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: integrations
source_repo: clio
source_path: backend-vault-docs/integrations/README.md
source_sha: 35aaf2f58579f99424043431762cd4535a906d260b3bdd7b83fe0b30ae55dd65
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Integrations & notifications

Outbound notifications, third-party data export, and automation bots that connect backend domains to external systems.

## Filmnet journeys served

- Push and notification management
- Third-party analytics/export pipelines
- Internal bot workflows

## Repositories

| Repo | Domain | Branch | Entrypoints | Vault scan |
| --- | --- | --- | --- | --- |
| `neptune/notification-management` | Notifications | `develop` | `Program.cs` | [[neptune-notification-management]] · `References/Business/Codebase/neptune-notification-management.md` |
| `filmnet-vod/thirdpartydataservice` | Third-party data export | `develop` | `Program.cs` | [[filmnet-vod-thirdpartydataservice]] · `References/Business/Codebase/filmnet-vod-thirdpartydataservice.md` |
| `filmnet-vod/intrack-worker` | — | — | — | `References/Business/Codebase/filmnet-vod-intrack-worker.md` _(scan pending)_ |

## Related

- [[../root/README|Backend hub]]
- [[../architecture/Product-Model-Backend]]
- [[Filmnet-System-Map]]
