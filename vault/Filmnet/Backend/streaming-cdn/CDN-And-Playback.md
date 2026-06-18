---
tags:
  - filmnet
  - backend
  - streaming-cdn
categories:
  - teams
  - backend
  - streaming-cdn
aliases:
  - "CDN and playback"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: streaming-cdn
source_repo: clio
source_path: backend-vault-docs/streaming-cdn/CDN-And-Playback.md
source_sha: f250caeeeea61232919351c96b0c52c389ee2198bfa8f3bbef506db2a1eb8187
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# CDN & playback pipeline (scan-inferred)

Streaming repos work together to deliver playable URLs and ops visibility.

| Stage | Repo | Role |
| --- | --- | --- |
| `neptune/cdn-manager` | Origin analyze, packaging, MP4/HLS metadata | [[neptune-cdn-manager]] · `References/Business/Codebase/neptune-cdn-manager.md` |
| `neptune/edge-manager` | Edge distribution | [[neptune-edge-manager]] · `References/Business/Codebase/neptune-edge-manager.md` |
| `neptune/precache-manager` | Precache warm-up | [[neptune-precache-manager]] · `References/Business/Codebase/neptune-precache-manager.md` |
| `neptune/vast` | Ad insertion (VAST) | [[neptune-vast]] · `References/Business/Codebase/neptune-vast.md` |
| `filmnet-vod/edge-monitoring` | Ops monitoring | [[filmnet-vod-edge-monitoring]] · `References/Business/Codebase/filmnet-vod-edge-monitoring.md` |

## Cross-repo edges (sample)

- `filmnet-vod/edge-monitoring` → `neptune/cdn-manager`
- `filmnet-vod/edge-monitoring` → `neptune/edge-manager`
- `filmnet-vod/edge-monitoring` → `neptune/notification-management`
- `filmnet-vod/edge-monitoring` → `neptune/precache-manager`
- `filmnet-vod/edge-monitoring` → `neptune/subscriptions`
- `filmnet-vod/edge-monitoring` → `neptune/user-activity`
- `filmnet-vod/edge-monitoring` → `neptune/vast`
- `neptune/cdn-manager` → `filmnet-vod/iplocator`
- `neptune/cdn-manager` → `neptune/edge-manager`
- `neptune/cdn-manager` → `neptune/notification-management`
- `neptune/cdn-manager` → `neptune/precache-manager`
- `neptune/cdn-manager` → `neptune/subscriptions`
- `neptune/cdn-manager` → `neptune/user-activity`
- `neptune/cdn-manager` → `neptune/vast`
- `neptune/cdn-manager` → `scrat/recommendation-system`
