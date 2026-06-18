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
  - "Advertising (VAST)"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Journey-Ads-VAST.md
source_sha: b61a1eaa3f224d38f19331660f5546ab0cbdb0ecc95cc6d81ba2c50db2db5037
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Advertising (VAST)

AVOD sessions request VAST decision before or during playback.

**Surfaces:** Camila · Indra · KMP (AVOD)

## Backend services

- [[Service-neptune-vast]] (`neptune/vast`) — Advertising (VAST)
- [[Service-neptune-cdn-manager]] (`neptune/cdn-manager`) — Streaming & CDN
- [[Service-scrat-scrat]] (`scrat/scrat`) — Core catalog & client API

## Related journeys

- [[Journey-Map]]
- [[Product-Model-Backend]]
