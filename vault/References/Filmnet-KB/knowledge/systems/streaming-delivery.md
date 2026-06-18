---
tags:
  - filmnet
  - general
  - filmnet-kb
categories:
  - teams
  - general
  - filmnet-kb
aliases:
  - "streaming-delivery"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/systems/streaming-delivery.md
source_sha: 96c28996e237cba6380de30222601ed50fc93e18dec9f7027f6e8f2db471eb8e
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Streaming Delivery

## Known Components

- video.js player
- ExoPlayer mobile/Android TV player
- playback JWT authorization is not currently used
- HLS delivery
- MP4 delivery
- nginx edge
- Apache Traffic Server shield
- nginx origins
- nginx-vod / kaltura module
- storage and datacenter infrastructure
- `neptune/cdn-manager`
- `neptune/cdn-monitoring-manager` / Edge Manager
- `neptune/precache-manager`
- `neptune/precache-agent`
- `neptune/vast`
- `scrat/scrat` playback/public API layer
- `filmnet-vod/edge-monitoring`
- `filmnet-vod/watchstat`
- `filmnet-vod/bulkactions`

## Known Delivery Flow

```text
client/player
  -> public API playback/config endpoints
  -> CDN Manager signed URL generation
  -> Edge Manager URL rewriting / edge selection
  -> nginx edge
  -> Apache Traffic Server shield
  -> nginx origin / storage
```

## Product and Engineering Notes

- Playback JWT authorization is not currently used in production.
- HLS is generated through the nginx-vod/kaltura stack.
- CDN and origin changes are high-risk and require DevOps/Infrastructure review.
- `scrat/scrat` exposes public playback routes for playback reporting and
  playback URL retrieval, and integrates with CDN Manager and VAST.
- `neptune/cdn-manager` owns video file records, transcode profiles, origin/
  backup/server-group configuration, signed HLS/MP4 URL generation, and CDN
  URL generation. `Api.Auth` is not currently used by nginx edge/origin
  auth-request layers.
- `neptune/cdn-monitoring-manager` is the Go Edge Manager service that rewrites
  playback/VAST URLs to selected `edge-*.filmnet.ir` domains based on content
  temperature, use case/ISP grouping, internet price, and active connections.
- Edge monitoring data is sent every second from Asiatech and TCI data centers.
- Current temperature rules: exclusive content is hot, older exclusive content
  is warm, other new content is cold, and all other content is archive.
- VAST is intentionally routed through hot edges.
- `neptune/precache-manager` coordinates cache warming by resolving content IDs,
  requesting signed URLs from CDN Manager, selecting hot edges, and calling edge
  agents. It is active in production; humans and automation can trigger
  `/precache`, which currently has no authentication in front of it. Failed
  status uses Telegram alerting.
- `neptune/precache-agent` runs on or near edge hosts and warms cache layers by
  fetching HLS playlists, segments, subtitles, iframe playlists, and MP4 URLs
  through the edge-local path.
- `neptune/vast` provides VAST/VMAP advertising APIs and tracking paths that can
  be integrated into playback flows.
- `filmnet-vod/edge-monitoring` reads edge and use-case metadata from CDN
  Manager, polls edge `StatsUrl` endpoints every second, writes optional Influx
  `edge_metrics` / `traffic_metrics`, and can send live edge load data to Edge
  Manager through gRPC.
- `filmnet-vod/watchstat` provides resume/watch-history/continue-watch APIs and
  supplier watch reports. It reads Watchstat data and enriches results with
  Scrat/CDN/subscription-related metadata.
- WatchStat is the canonical gRPC read service for resume/watch history.
  Playback workers in `filmnet-vod/filmnetvodtools` write rows consumed by
  WatchStat.
- `filmnet-vod/bulkactions` can build CDN MP4 download URLs and download files
  locally for manual operations; it should not be treated as a normal playback
  service.
- Camila uses `video.js`; Indra mobile and Android TV use ExoPlayer.
- Camila source contains HLS, MP4, subtitle/VTT, live-stream, and VAST/VMAP
  integration paths.
- Carla source contains MP4 and HLS paths, although the product rule previously
  recorded as MP4-only is confirmed for production. HLS is currently turned off
  for older TV compatibility.
- Indra mobile contains the source-confirmed offline viewing implementation
  using Room, WorkManager, notifications, download manager code, and offline
  player screens.

## Unknowns

- cache invalidation runbook beyond file-path invalidation
- origin storage layout
- packager ownership
- subtitle rendering behavior by client
- exact VAST enablement rules by platform/content beyond admin-panel config
- playback incident detection and escalation beyond edge monitoring and human
  reports
- exact production topology for CDN Manager, Edge Manager, precache manager, and
  edge agents
- which Influx dashboards/alerts consume edge-monitoring metrics
- whether manual MP4 download helpers in `filmnet-vod/bulkactions` are still
  used operationally
