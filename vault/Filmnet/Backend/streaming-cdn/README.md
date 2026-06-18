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
  - "Streaming & CDN"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: streaming-cdn
source_repo: clio
source_path: backend-vault-docs/streaming-cdn/README.md
source_sha: ae3e8998b40db64bdcfbb6a00a52f2e8d36a2a3636c1bbd2151b4cbf711517b0
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Streaming & CDN

Video packaging, CDN orchestration, edge delivery, precache, and VAST ad insertion for HLS/MP4 playback on web and ExoPlayer clients.

## Filmnet journeys served

- Watch — HLS/MP4, subtitles, adaptive streaming
- CDN file analyze and edge URL generation
- Advertising (VAST) where configured

## Repositories

| Repo | Domain | Branch | Entrypoints | Vault scan |
| --- | --- | --- | --- | --- |
| `neptune/cdn-manager` | Streaming & CDN | `develop` | `Program.cs`, `Program.cs` | [[neptune-cdn-manager]] · `References/Business/Codebase/neptune-cdn-manager.md` |
| `neptune/edge-manager` | Streaming & CDN (edge) | `main` | — | [[neptune-edge-manager]] · `References/Business/Codebase/neptune-edge-manager.md` |
| `neptune/precache-manager` | Streaming & CDN (precache) | `main` | — | [[neptune-precache-manager]] · `References/Business/Codebase/neptune-precache-manager.md` |
| `neptune/precache-agent` | — | — | — | `References/Business/Codebase/neptune-precache-agent.md` _(scan pending)_ |
| `neptune/vast` | Advertising (VAST) | `develop` | `Program.cs`, `Program.cs` | [[neptune-vast]] · `References/Business/Codebase/neptune-vast.md` |
| `filmnet-vod/edge-monitoring` | Streaming ops & monitoring | `main` | `Program.cs` | [[filmnet-vod-edge-monitoring]] · `References/Business/Codebase/filmnet-vod-edge-monitoring.md` |
| `neptune/cdndasbord` | — | — | — | `References/Business/Codebase/neptune-cdndasbord.md` _(scan pending)_ |
| `neptune/cdn-monitoring-manager` | — | — | — | `References/Business/Codebase/neptune-cdn-monitoring-manager.md` _(scan pending)_ |

## Related

- [[../root/README|Backend hub]]
- [[../architecture/Product-Model-Backend]]
- [[Filmnet-System-Map]]
