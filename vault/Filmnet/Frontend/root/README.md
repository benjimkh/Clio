---
tags:
  - filmnet
  - frontend
categories:
  - teams
  - frontend
aliases:
  - "Frontend documentation hub"
created: 2026-06-18
cssclasses:
  - team-frontend
  - clio-native
team: Frontend
topic: root
source_repo: clio
source_path: frontend-vault-docs/root/README.md
source_sha: 3848c4689c077b1c3bb1438ba7d772bd49e7b3080474848106bda61287f69d90
synced_at: 2026-06-18T08:40:01+00:00
upstream_status: active
clio_mirror: false
---

# Frontend documentation hub

Curated **client-surface** guides for Filmnet web and admin repos. Tier-1 scans live under `References/Business/Frontend/`. **6/6** repos documented (3 tier-1 scans + 3 tier-0 curated stubs). Refresh: `./run.sh frontend-vault-docs`.

## Topics

- [[architecture/README|Architecture & client surfaces]]
- [[consumer-web/README|Consumer web (filmnet.ir)]]
- [[tv-web/README|TV web (tv.filmnet.ir)]]
- [[admin/README|Admin & internal tools]]
- [[marketing/README|Marketing & landing]]
- [[mobile-web/README|Mobile web / hybrid shells]]

## Related vault

- [[../Backend/root/README|Backend hub]] — APIs, entitlement, CDN
- [[../Mobile/New/README|Mobile (KMP)]] — iOS / multi-platform
- [[../Mobile/Legacy/README|Mobile (Indra legacy)]]
- [[../../References/Business/Frontend-Codebase-Index|Frontend codebase index]]
- [[../../References/Business/Filmnet-System-Map|Filmnet system map]]

## Commands

- `./run.sh frontend-clone` — clone/pull frontend repos
- `./run.sh frontend-scan` — tier-1 scan → `References/Business/Frontend/`
- `./run.sh frontend-vault-docs` — regenerate this tree
- `./run.sh codebase-sync` — full clone, scan, guides, graphify
