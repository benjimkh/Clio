---
tags:
  - filmnet
  - backend
  - catalog-api
categories:
  - teams
  - backend
  - catalog-api
aliases:
  - "Catalog & client API"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: catalog-api
source_repo: clio
source_path: backend-vault-docs/catalog-api/README.md
source_sha: 81b6334e33b5e4ee74aea53dc66fd53a09d36972ad518338d1ac5912877a40f6
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Catalog & client API

Public and internal APIs for catalog browse, content detail, search, and recommendations consumed by Camila, Indra, KMP, and Carla.

## Filmnet journeys served

- Browse & discover — home, categories, search, content detail
- Authentication and session payloads for clients
- Recommendation feeds (`scrat/recommendation-system`)

## Repositories

| Repo | Domain | Branch | Entrypoints | Vault scan |
| --- | --- | --- | --- | --- |
| `scrat/scrat` | Core catalog & client API | `develop` | `Program.cs`, `Program.cs` | [[scrat-scrat]] · `References/Business/Codebase/scrat-scrat.md` |
| `scrat/recommendation-system` | Recommendations | `develop` | — | [[scrat-recommendation-system]] · `References/Business/Codebase/scrat-recommendation-system.md` |
| `neptune/backofficeapigateway` | — | — | — | `References/Business/Codebase/neptune-backofficeapigateway.md` _(scan pending)_ |
| `neptune/grpc-contract` | — | — | — | `References/Business/Codebase/neptune-grpc-contract.md` _(scan pending)_ |

## Related

- [[../root/README|Backend hub]]
- [[../architecture/Product-Model-Backend]]
- [[Filmnet-System-Map]]
