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
  - "Client surface map"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Client-Surface-Map.md
source_sha: 53edf0b41ea7c084cde35a7cddac3d844f41280bd14207880039b78497e30f61
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Client surfaces → backend

| Surface | Where | Primary backend | Playback |
| --- | --- | --- | --- |
| **Camila** | filmnet.ir | [[Service-scrat-scrat]] | video.js + CDN stack |
| **Indra** | Android / TV | [[Service-scrat-scrat]] (+ legacy [[Service-scrat-indra]]) | ExoPlayer |
| **KMP** | iOS / multi | [[Service-scrat-scrat]] | shared player module |
| **Carla** | tv.filmnet.ir | [[Service-scrat-scrat]] | MP4 web |
| **Admin** | internal | [[Service-filmnet-vod-filmnetvodtools]] · panels | — |

Full UX baseline: [[Product-Model-Backend]]. Mobile docs: [[Mobile/New/README]].
