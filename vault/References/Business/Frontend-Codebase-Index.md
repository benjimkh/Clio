---
tags:
  - filmnet
  - business
  - frontend
  - codebase
  - index
categories:
  - references
  - business
aliases:
  - "Frontend codebase index"
created: 2026-06-18
cssclasses:
  - clio-native
  - business-intel
topic: frontend
source_repo: clio
synced_at: 2026-06-18T07:39:08+00:00
clio_mirror: false
---

# Frontend codebase index

Registry of Filmnet frontend repos mirrored in the vault (Obsidian `References/Business/Frontend/`).

See also [[Codebase-Index]] · [[Filmnet-System-Map]] · `config/frontend_repos.yaml`.

| Repo | Branch | Local clone | Vault scan | KB discovery | Rescan |
| --- | --- | --- | --- | --- | --- |
| `scrat/camila` | `develop` | ✓ `/Users/benji/Desktop/Develop/camila` | ✓ `References/Business/Frontend/scrat-camila.md` | ✓ | `./run.sh frontend-scan --force` |
| `scrat/carla` | `develop` | ✓ `/Users/benji/Desktop/Develop/carla` | ✓ `References/Business/Frontend/scrat-carla.md` | ✓ | `./run.sh frontend-scan --force` |
| `scrat/anil` | `develop` | — `/Users/benji/Desktop/Develop/frontend/scrat/anil` | — `References/Business/Frontend/scrat-anil.md` | ✓ | `./run.sh frontend-scan --force` |
| `neptune/anouk` | `develop` | — `/Users/benji/Desktop/Develop/frontend/neptune/anouk` | — `References/Business/Frontend/neptune-anouk.md` | ✓ | `./run.sh frontend-scan --force` |
| `filmnet-v2/filmnet-admin-panel` | `develop` | — `/Users/benji/Desktop/Develop/frontend/filmnet-v2/filmnet-admin-panel` | — `References/Business/Frontend/filmnet-v2-filmnet-admin-panel.md` | ✓ | `./run.sh frontend-scan --force` |
| `filmnet-v2/custom-landing` | `develop` | — `/Users/benji/Desktop/Develop/frontend/filmnet-v2/custom-landing` | — `References/Business/Frontend/filmnet-v2-custom-landing.md` | ✓ | `./run.sh frontend-scan --force` |
| `scrat/indra` | `develop` | ✓ `/Users/benji/Desktop/Develop/Indra` | ✓ `References/Business/Frontend/scrat-indra.md` | ✓ | `./run.sh frontend-scan --force` |

## Commands

- `./run.sh frontend-clone` — clone/pull repos under `Develop/frontend/` (or `local_path` overrides)
- `./run.sh frontend-scan` — tier-1 scan → `References/Business/Frontend/`
- `./run.sh codebase-sync` — backend + frontend clone, scan, graphify rebuild
