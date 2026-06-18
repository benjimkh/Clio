---
tags:
  - filmnet
  - backend
  - playback-analytics
categories:
  - teams
  - backend
  - playback-analytics
aliases:
  - "filmnet-vod/iplocator"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: playback-analytics
source_repo: clio
source_path: backend-vault-docs/playback-analytics/Service-filmnet-vod-iplocator.md
source_sha: 9d4e8538772b4a76f7c1eede5ef6901b4e6cc0fe32564ad0f882b9383114929f
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: filmnet-vod/iplocator
clio_mirror: false
---

# filmnet-vod/iplocator

**Domain:** Geo / ISP context · **Topic:** [[playback-analytics/README|playback-analytics]]

## Filmnet role

Geo / ISP hints for entitlement, CDN, and compliance.

## Tier-1 scan

- Full scan: [[filmnet-vod-iplocator]]
- Deep analyze: `./run.sh backend-analyze filmnet-vod/iplocator`

- Branch: `develop` · commit `b2d64492cc1f`
- Languages: C#, JSON, YAML, Protobuf
- Deprecation signals: 0 

## Entrypoints

- `Filmnet.VOD.IpLocator.Updator/Program.cs`
- `Filmnet.VOD.IpLocator.Api/Program.cs`

## gRPC methods (sample)

- `Filmnet.VOD.IpLocator.Api/Protos/IpLocatorGrpc.proto`
- `GetDescriptor`
- `IsIranian`

## Related services

- `filmnet-vod/watchstat` → [[Service-filmnet-vod-watchstat]]
- `scrat/recommendation-system` → [[Service-scrat-recommendation-system]]
- `scrat/scrat` → [[Service-scrat-scrat]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
