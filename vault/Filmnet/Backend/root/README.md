---
tags:
  - filmnet
  - backend
categories:
  - teams
  - backend
aliases:
  - "Backend documentation hub"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: root
source_repo: clio
source_path: backend-vault-docs/root/README.md
source_sha: 46270cbf4944187efcc969ca2f61ef812b7fbca888193f078b9ae95192c43104
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Filmnet backend documentation

Curated backend corpus for Clio consult, feature bake, and vault browse — mirrors the **Mobile → New** pattern (topic guides + links to tier-1 scans).

**17/28** repos have tier-1 scans under `References/Business/Codebase/`. Refresh: `./run.sh backend-vault-docs`.

See also [[Filmnet-System-Map]] · [[Filmnet-Business-Overview]] · [[Deprecated-Services-Map]] · [[Codebase-Index]].

## Topics

| Topic | Guide |
| --- | --- |
| Architecture & product fit | [[Product-Model-Backend]] · [[Service-Topology]] · [[Journey-Map]] · [[Glossary]] |
| Subscriptions & billing | [[Entitlement-Flow]] · [[SSO-And-Partner-Auth]] · [[Journey-Subscribe]] |
| Catalog & client API | [[Client-API-Surface]] · [[Journey-Browse-Detail]] |
| Streaming & CDN | [[CDN-And-Playback]] · [[Journey-Watch-Playback]] |
| Playback & analytics | [[Journey-Continue-Watching]] |
| Integrations & notifications | [[Journey-Notifications]] |
| Ops & admin tooling | admin & bots |

## Commands

- `./run.sh backend-clone` — clone/pull backend repos
- `./run.sh backend-scan` — tier-1 scan → `References/Business/Codebase/`
- `./run.sh backend-vault-docs` — regenerate this tree
- `./run.sh backend-analyze <group/name>` — 14B deep dive → scan note
- `./run.sh codebase-sync` — clone + scan + vault docs + graphify

## Journeys & reference

- [[Journey-Map]] — user journeys → backend repos
- [[Glossary]] · [[Client-Surface-Map]] · [[Domain-Index]]
- [[Filmnet-SVOD-Model]] — business model (backend lens)
