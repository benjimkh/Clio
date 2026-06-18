---
tags:
  - filmnet
  - business
  - intake
  - partners
  - done
  - tapsi
  - bale
categories:
  - references
  - business
aliases:
  - "Partner products"
  - "OEM partners"
  - "DONE partner"
created: 2026-06-18
cssclasses:
  - clio-native
  - business-intel
topic: partners
source_repo: clio
synced_at: 2026-06-18T14:00:00+00:00
clio_mirror: false
---

# Partner & OEM products index

Product and **distribution partner** names that appear in intake requests. Maps spoken names → technical surfaces → vault evidence.

## DONE

**DONE** appears in intake as a **product/partner token** (e.g. *"SSO for Done"*). Vault does not yet pin a single git repo to DONE — treat tasks as **partner SSO or OEM subscription** until product confirms:

| Field | Intake default |
| --- | --- |
| Likely type | Partner SSO or OEM-branded subscription channel |
| Surfaces to check | Camila (web SSO), Indra/KMP (OEM flavor), payment worker |
| Backend | `filmnet-vod/payment` (`SSOSubscription`), `neptune/subscriptions` |
| Frontend | `scrat/camila` SSO routes if web-only |
| Open questions | Exact partner legal name, callback URLs, active environments, design link |

**Draft Jira team:** start **Frontend** if web SSO UI; **Backend** if cron/entitlement; **Mobile** if app flavor — use assignee lane when named.

## Tapsi

| Field | Value |
| --- | --- |
| Type | Ride-hailing partner SSO (web) |
| Surface | Camila — `/sso/tapsi` |
| Vault | [[Partner-SSO-Integrations]] · [[scrat-camila]] |

## Bale

| Field | Value |
| --- | --- |
| Type | Messenger partner SSO + bot entry |
| Surface | Camila `/sso/bale`; bot `filmnet-vod/filmnet-bot` |
| Vault | [[Partner-SSO-Integrations]] · [[filmnet-vod-filmnet-bot]] |

## Homa / Huma

| Field | Value |
| --- | --- |
| Type | Android OEM / store distribution channel |
| Surface | `scrat/indra`, KMP flavors (`huma`) |
| Vault | `References/Filmnet-KB/product-KB/product-surfaces.md` |
| Note | Production plan for Homa SSO may still be open — check product KB |

## Store & OEM channels (mobile)

Cafe Bazaar · Myket · gPlus · SamElectronic · Huawei · Netbox — see product surfaces KB. Intake label: `team-mobile`, distribution channel in Specifications.

## Filmnet client code names

| Name | Repo | Role |
| --- | --- | --- |
| **Camila** | `scrat/camila` | filmnet.ir consumer web |
| **Carla** | `scrat/carla` | tv.filmnet.ir |
| **Indra** | `scrat/indra` | Legacy Android / Android TV |
| **Anil** | `scrat/anil` | Legacy admin |
| **Anouk** | `neptune/anouk` | Newer admin |
| **KMP** | Filmnet-KMP | Cross-platform mobile replacement |

## See also

- [[Intake-Knowledge-Index]] · [[Partner-SSO-Integrations]]
- [[Filmnet-Business-Overview]] · [[../Filmnet/Frontend/architecture/Product-Model-Frontend]]
