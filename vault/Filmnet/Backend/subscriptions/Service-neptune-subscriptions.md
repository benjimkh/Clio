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
  - "neptune/subscriptions"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: subscriptions
source_repo: clio
source_path: backend-vault-docs/subscriptions/Service-neptune-subscriptions.md
source_sha: 6daf5e1545feb2316e70de7d3564375fa47ed723c94cba0a8beb18b691ffa747
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: neptune/subscriptions
clio_mirror: false
---

# neptune/subscriptions

**Domain:** Subscription & entitlement · **Topic:** [[subscriptions/README|subscriptions]]

## Filmnet role

Owns **subscription plans, discounts, and entitlement policy** consumed by payment and client APIs. Legacy GUID discount shapes still appear in scans — coordinate with [[filmnet-vod-payment]].

## Tier-1 scan

- Full scan: [[neptune-subscriptions]]
- Deep analyze: `./run.sh backend-analyze neptune/subscriptions`

- Branch: `develop` · commit `2fabc34096f1`
- Languages: C#, JSON, Markdown, JavaScript, YAML
- Deprecation signals: 0 

## Entrypoints

- `src/Presentation/Subscription.Api.Internal/Program.cs`
- `src/Presentation/Subscription.Web/Program.cs`
- `src/Presentation/Subscription.Api/Program.cs`
- `src/Presentation/Subscription.Mock/Program.cs`

## Related services

- `filmnet-vod/payment` → [[Service-filmnet-vod-payment]]
- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]
- `neptune/vast` → [[Service-neptune-vast]]
- `scrat/recommendation-system` → [[Service-scrat-recommendation-system]]
- `scrat/scrat` → [[Service-scrat-scrat]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
