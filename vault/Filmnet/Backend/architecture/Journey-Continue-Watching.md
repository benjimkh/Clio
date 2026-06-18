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
  - "Continue watching & library"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Journey-Continue-Watching.md
source_sha: 795868399ca51e227d84c5ee4b5acff888572e99f584db5243ad679c57b95385
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Continue watching & library

**watchstat** stores progress; home **Continue Watching** rails read this state via scrat APIs.

**Surfaces:** All clients

## Backend services

- [[Service-filmnet-vod-watchstat]] (`filmnet-vod/watchstat`) — Watch history & resume
- [[Service-neptune-user-activity]] (`neptune/user-activity`) — User activity & analytics
- [[Service-scrat-scrat]] (`scrat/scrat`) — Core catalog & client API

## Related journeys

- [[Journey-Map]]
- [[Product-Model-Backend]]
