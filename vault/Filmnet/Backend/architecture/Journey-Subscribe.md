---
tags:
  - filmnet
  - backend
  - architecture
categories:
  - teams
  - backend
  - architecture
aliases:
  - "Subscribe & rent"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Journey-Subscribe.md
source_sha: d3846fed0653d91f61235db9093bd18123958987cd18a768278eb701be1ebd28
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Subscribe & rent

User picks a package on web or app → client calls **scrat** for catalog context → **payment** creates transaction → **subscriptions** records entitlement → playback APIs check active subscription before CDN URLs.

**Surfaces:** Camila · Indra · KMP

## Backend services

- [[Service-scrat-scrat]] (`scrat/scrat`) — Core catalog & client API
- [[Service-neptune-subscriptions]] (`neptune/subscriptions`) — Subscription & entitlement
- [[Service-filmnet-vod-payment]] (`filmnet-vod/payment`) — Payment & billing
- [[Service-filmnet-vod-filmnet.vod.subscription]] (`filmnet-vod/filmnet.vod.subscription`) — Subscription & entitlement (VOD)

## Related journeys

- [[Journey-Map]]
- [[Product-Model-Backend]]
