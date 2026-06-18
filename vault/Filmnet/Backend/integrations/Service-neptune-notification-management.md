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
  - "neptune/notification-management"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: integrations
source_repo: clio
source_path: backend-vault-docs/integrations/Service-neptune-notification-management.md
source_sha: dcf9ed498d2a3a4ca1439ccb84be43703aaab4e39dfaf298588afe837453ecd8
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: neptune/notification-management
clio_mirror: false
---

# neptune/notification-management

**Domain:** Notifications · **Topic:** [[integrations/README|integrations]]

## Filmnet role

Push and notification dispatch to mobile clients.

## Tier-1 scan

- Full scan: [[neptune-notification-management]]
- Deep analyze: `./run.sh backend-analyze neptune/notification-management`

- Branch: `develop` · commit `277737e7cf08`
- Languages: C#, JSON, YAML
- Deprecation signals: 3 · see [[Deprecated-Services-Map]]

## Entrypoints

- `src/Presentation/Api/Program.cs`

## Related services

- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]
- `neptune/vast` → [[Service-neptune-vast]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
