---
tags:
  - filmnet
  - business
  - frontend
  - codebase
  - scrat
  - curated
categories:
  - references
  - business
aliases:
  - "Frontend scan: scrat/anil"
created: 2026-06-18
cssclasses:
  - clio-native
  - business-intel
topic: frontend
source_repo: clio
synced_at: 2026-06-18T14:00:00+00:00
clio_mirror: false
frontend_repo_id: scrat/anil
frontend_vault_slug: scrat-anil
scan_tier: curated
---

# Frontend scan: scrat/anil

**Tier-0 curated** (no codebase scan on consumer Mac). Operator refresh: `./run.sh frontend-scan --force` on VPN.

## Repository

- URL: `https://git.scratnet.com/scrat/anil`
- Branch: `develop` (expected)
- Role: **Legacy VOD admin panel** over Scrat internal APIs — content team and call center

## Product role

| Field | Value |
| --- | --- |
| Surface | Admin & backoffice (legacy) |
| Users | Internal content ops, support |
| APIs | Scrat internal/catalog APIs (not consumer `Api.Public`) |
| Successor | `filmnet-v2/filmnet-admin-panel` + `neptune/anouk` — migration in flight |

## Intake routing

| Task type | Team | Labels |
| --- | --- | --- |
| Admin UI, CMS workflows | Frontend | `team-frontend`, `admin`, `anil` |
| Catalog API changes | Backend | `scrat/scrat` |

## Related vault

- [[../../Filmnet/Frontend/admin/App-scrat-anil]] · [[../../Filmnet/Frontend/mobile-web/README]]
- `References/Filmnet-KB/product-KB/product-surfaces.md`
- [[Intake-Knowledge-Index]]

## Stack (validate on rescan)

- Expected: web admin (legacy stack) — run tier-1 scan for exact framework versions
