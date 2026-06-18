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
  - "Browse & content detail"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Journey-Browse-Detail.md
source_sha: b689683d0bfa7a60ef940935f608e32198d1447778c0291fccf7447fbea37d76
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Browse & content detail

Home rails, search, genres, and title detail pages are served from **scrat** with optional **recommendation-system** shelves. No UGC upload — catalog is editorial/CMS.

**Surfaces:** Camila · Indra · KMP · Carla

## Backend services

- [[Service-scrat-scrat]] (`scrat/scrat`) — Core catalog & client API
- [[Service-scrat-recommendation-system]] (`scrat/recommendation-system`) — Recommendations

## Related journeys

- [[Journey-Map]]
- [[Product-Model-Backend]]
