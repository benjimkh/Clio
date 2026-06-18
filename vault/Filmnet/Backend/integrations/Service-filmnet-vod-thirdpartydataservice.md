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
  - "filmnet-vod/thirdpartydataservice"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: integrations
source_repo: clio
source_path: backend-vault-docs/integrations/Service-filmnet-vod-thirdpartydataservice.md
source_sha: dddc83e389559a4931a99e676b954d11ed200372c8219372c705fe7cd23394bb
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: filmnet-vod/thirdpartydataservice
clio_mirror: false
---

# filmnet-vod/thirdpartydataservice

**Domain:** Third-party data export · **Topic:** [[integrations/README|integrations]]

## Filmnet role

Exports catalog/usage data to external partners.

## Tier-1 scan

- Full scan: [[filmnet-vod-thirdpartydataservice]]
- Deep analyze: `./run.sh backend-analyze filmnet-vod/thirdpartydataservice`

- Branch: `develop` · commit `64fa75cc8118`
- Languages: C#, JSON, YAML
- Deprecation signals: 0 

## Entrypoints

- `ThirdPartyDataService/Program.cs`

## Related services

- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]
- `neptune/vast` → [[Service-neptune-vast]]
- `scrat/recommendation-system` → [[Service-scrat-recommendation-system]]
- `scrat/scrat` → [[Service-scrat-scrat]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
