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
  - "Cinema online (tickets)"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Journey-Cinema-Online.md
source_sha: e7fe192909c71b2b735e2fa05ceeb4157b3e0dddb0fd730b1503ba08a8341c0e
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Cinema online (tickets)

Ticket purchase flow parallels SVOD but separate product surface — confirm in scrat controllers.

**Surfaces:** Camila · apps

## Backend services

- [[Service-scrat-scrat]] (`scrat/scrat`) — Core catalog & client API
- [[Service-neptune-subscriptions]] (`neptune/subscriptions`) — Subscription & entitlement
- [[Service-filmnet-vod-payment]] (`filmnet-vod/payment`) — Payment & billing

## Related journeys

- [[Journey-Map]]
- [[Product-Model-Backend]]
