---
tags:
  - filmnet
  - frontend
  - architecture
categories:
  - teams
  - frontend
  - architecture
aliases:
  - "Frontend product model"
created: 2026-06-18
cssclasses:
  - team-frontend
  - clio-native
team: Frontend
topic: architecture
source_repo: clio
source_path: frontend-vault-docs/architecture/Product-Model-Frontend.md
source_sha: 82974ab6ebff23dd12038ea1efdb60b40493c0c4423fbb431962936d1d07b8cf
synced_at: 2026-06-18T08:40:01+00:00
upstream_status: active
clio_mirror: false
---

# Frontend product model

How Filmnet **client surfaces** map to backend domains. Confirm UX details with product — this is scan- and vault-derived.

## Surfaces

| Surface | Repo | Backend dependency | Mobile docs |
| --- | --- | --- | --- |
| **Camila** (filmnet.ir) | [[consumer-web/App-scrat-camila|scrat/camila]] | [[../Backend/catalog-api/Service-scrat-scrat|scrat/scrat]] · payment | [[../Mobile/New/README|KMP]] |
| **Carla** (TV web) | [[tv-web/App-scrat-carla|scrat/carla]] | scrat + CDN MP4 | — |
| **Admin** | [[admin/App-filmnet-v2-filmnet-admin-panel|filmnet-admin-panel]] | backoffice APIs | — |
| **Landing** | [[marketing/App-filmnet-v2-custom-landing|custom-landing]] | marketing CMS | — |
| **KMP / Indra** | — | scrat APIs | [[../Mobile/New/README|New]] · [[../Mobile/Legacy/README|Legacy]] |

## Playback stack

- **Camila** — video.js + HLS from CDN stack ([[../Backend/streaming-cdn/README|streaming-cdn]])
- **Carla** — lean MP4 paths
- **Indra / KMP** — ExoPlayer (see Mobile tree, not Frontend)

## Scanned repos

- `scrat/camila` — [[scrat-camila]] · `References/Business/Frontend/scrat-camila.md`
- `scrat/carla` — [[scrat-carla]] · `References/Business/Frontend/scrat-carla.md`
- `scrat/anil` — `References/Business/Frontend/scrat-anil.md` _(scan pending)_
- `neptune/anouk` — `References/Business/Frontend/neptune-anouk.md` _(scan pending)_
- `filmnet-v2/filmnet-admin-panel` — `References/Business/Frontend/filmnet-v2-filmnet-admin-panel.md` _(scan pending)_
- `filmnet-v2/custom-landing` — `References/Business/Frontend/filmnet-v2-custom-landing.md` _(scan pending)_

See also [[Client-Surface-Index]] · [[../Backend/architecture/Client-Surface-Map|Backend client map]].
