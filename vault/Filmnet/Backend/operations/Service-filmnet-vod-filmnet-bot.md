---
tags:
  - filmnet
  - backend
  - operations
categories:
  - teams
  - backend
  - operations
aliases:
  - "filmnet-vod/filmnet-bot"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: operations
source_repo: clio
source_path: backend-vault-docs/operations/Service-filmnet-vod-filmnet-bot.md
source_sha: e6fd9812f665f569e6d1567f20fa42cf5c309d48a272990435fe8f4d2b97a13f
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: filmnet-vod/filmnet-bot
clio_mirror: false
---

# filmnet-vod/filmnet-bot

**Domain:** Bot / automation · **Topic:** [[operations/README|operations]]

## Filmnet role

Automation bot integrating with catalog and recommendations.

## Tier-1 scan

- Full scan: [[filmnet-vod-filmnet-bot]]
- Deep analyze: `./run.sh backend-analyze filmnet-vod/filmnet-bot`

- Branch: `develop` · commit `8594755d73a4`
- Languages: C#, JSON, YAML
- Deprecation signals: 0 

## Entrypoints

- `Program.cs`

## Related services

- `scrat/recommendation-system` → [[Service-scrat-recommendation-system]]
- `scrat/scrat` → [[Service-scrat-scrat]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
