---
tags:
  - filmnet
  - backend
  - subscriptions
categories:
  - teams
  - backend
  - subscriptions
aliases:
  - "filmnet-vod/filmnet.vod.subscription"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: subscriptions
source_repo: clio
source_path: backend-vault-docs/subscriptions/Service-filmnet-vod-filmnet.vod.subscription.md
source_sha: 5b1da34f6ad596040528f33ee218e9de93b897e20ec7b635a704f22dd03840c1
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: filmnet-vod/filmnet.vod.subscription
clio_mirror: false
---

# filmnet-vod/filmnet.vod.subscription

**Domain:** Subscription & entitlement (VOD) · **Topic:** [[subscriptions/README|subscriptions]]

## Filmnet role

VOD-facing subscription API layer; bridges clients to Neptune subscription domain.

## Tier-1 scan

- Full scan: [[filmnet-vod-filmnet.vod.subscription]]
- Deep analyze: `./run.sh backend-analyze filmnet-vod/filmnet.vod.subscription`

- Branch: `develop` · commit `a72120b75e3f`
- Languages: C#, JSON, YAML, Markdown
- Deprecation signals: 0 

## Entrypoints

- `src/Presentation/Api/Program.cs`

## Related services

- `filmnet-vod/payment` → [[Service-filmnet-vod-payment]]
- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]
- `neptune/vast` → [[Service-neptune-vast]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
