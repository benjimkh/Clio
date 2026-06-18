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
  - "Journey map (index)"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Journey-Map.md
source_sha: e88e43fef6732cfd26dd9757c9be1a4a9541401c0a7d7dcd5a5663703919380c
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Filmnet user journeys → backend

Maps **subscriber journeys** on Filmnet.ir and apps to backend repos. Tier-1 from scans + product model — not a product spec.

See [[Product-Model-Backend]] · [[Client-Surface-Map]] · [[Glossary]].

| Journey | Surfaces | Backend repos |
| --- | --- | --- |
| [[Journey-Subscribe|Subscribe & rent]] | Camila · Indra · KMP | `scrat/scrat`, `neptune/subscriptions`, `filmnet-vod/payment`, `filmnet-vod/filmnet.vod.subscription` |
| [[Journey-Browse-Detail|Browse & content detail]] | Camila · Indra · KMP · Carla | `scrat/scrat`, `scrat/recommendation-system` |
| [[Journey-Watch-Playback|Watch & playback]] | Camila (video.js) · Indra/KMP (ExoPlayer) · Carla (MP4) | `scrat/scrat`, `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/vast`, `filmnet-vod/payment` |
| [[Journey-Continue-Watching|Continue watching & library]] | All clients | `filmnet-vod/watchstat`, `neptune/user-activity`, `scrat/scrat` |
| [[Journey-Cinema-Online|Cinema online (tickets)]] | Camila · apps | `scrat/scrat`, `neptune/subscriptions`, `filmnet-vod/payment` |
| [[Journey-Notifications|Push & notifications]] | Indra · KMP | `neptune/notification-management`, `scrat/scrat` |
| [[Journey-Ads-VAST|Advertising (VAST)]] | Camila · Indra · KMP (AVOD) | `neptune/vast`, `neptune/cdn-manager`, `scrat/scrat` |
