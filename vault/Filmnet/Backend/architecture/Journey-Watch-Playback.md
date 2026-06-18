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
  - "Watch & playback"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Journey-Watch-Playback.md
source_sha: 70c1b538d8601bdde3c1f6a89d6a6520bb128dad1146b9bd2d0018caab0fbbfd
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Watch & playback

Entitled user requests play URL → scrat/CDN stack returns HLS/MP4 → **vast** may insert ads on AVOD → players use ExoPlayer or video.js.

**Surfaces:** Camila (video.js) · Indra/KMP (ExoPlayer) · Carla (MP4)

## Backend services

- [[Service-scrat-scrat]] (`scrat/scrat`) — Core catalog & client API
- [[Service-neptune-cdn-manager]] (`neptune/cdn-manager`) — Streaming & CDN
- [[Service-neptune-edge-manager]] (`neptune/edge-manager`) — Streaming & CDN (edge)
- [[Service-neptune-vast]] (`neptune/vast`) — Advertising (VAST)
- [[Service-filmnet-vod-payment]] (`filmnet-vod/payment`) — Payment & billing

## Related journeys

- [[Journey-Map]]
- [[Product-Model-Backend]]
