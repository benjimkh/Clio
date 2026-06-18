---
tags:
  - filmnet
  - frontend
  - architecture
categories:
  - teams
  - frontend
  - architecture
aliases:
  - "Client journey map"
created: 2026-06-18
cssclasses:
  - team-frontend
  - clio-native
team: Frontend
topic: architecture
source_repo: clio
source_path: frontend-vault-docs/architecture/Client-Journey-Map.md
source_sha: 3b837da4364f5ad8cdb2a62c1794ce398f8b1429fd1a20636af5bf8c46e997e0
synced_at: 2026-06-18T08:40:01+00:00
upstream_status: active
clio_mirror: false
---

# Client journey map (frontend lens)

User journeys as experienced on **web/admin** clients — backend detail in [[../Backend/architecture/Journey-Map|Backend journey map]].

## Subscribe (Camila)

Package picker → payment redirect → entitlement reflected in UI → playback enabled. APIs: [[../Backend/subscriptions/README|subscriptions]] · [[../Backend/catalog-api/Service-scrat-scrat|scrat]].

## Browse & detail

Home rails, search, genres, title detail — **Camila** routes from tier-1 scan. Scan: [[scrat-camila]] · `References/Business/Frontend/scrat-camila.md`.

## Watch

video.js player on Camila; Carla uses simplified MP4. CDN URLs from [[../Backend/streaming-cdn/CDN-And-Playback|CDN pipeline]].

## Admin ops

VOD admin: `References/Business/Frontend/filmnet-v2-filmnet-admin-panel.md` _(scan pending)_.
