---
tags:
  - filmnet
  - business
  - intake
  - knowledge
categories:
  - references
  - business
aliases:
  - "Intake knowledge index"
  - "Jira intake KB map"
created: 2026-06-18
cssclasses:
  - clio-native
  - business-intel
topic: intake
source_repo: clio
synced_at: 2026-06-18T14:00:00+00:00
clio_mirror: false
---

# Intake knowledge index

Canonical map for **Filmnet Jira intake** (Telegram bot, panel). Intake queries Clio vault via multi-lane search — use this note to find the right corpus before drafting `jira_draft.v1`.

**No local git clones required** — intake reads published markdown only.

## How intake searches

| Lane | Trigger | Team filter | Use |
| --- | --- | --- | --- |
| Broad | Full user message | (all) | General context |
| Concept | Acronyms (`SSO`, `CDN`, `VAST`) and products (`DONE`, `Tapsi`, `Camila`) | Backend + Business | Domain facts |
| Assignee | Names (`benyamin` → `benji` → Mobile) | Assignee's team | Surface norms, Jira rules |

## Team routing (assignee → vault)

| Telegram / spoken | Handle | Clio team | Start here |
| --- | --- | --- | --- |
| Benyamin, Benji, بنیامین | `benji` | **Mobile** | [[../Filmnet/Mobile/development/INTAKE-ROUTING]] · [[../Filmnet/Mobile/development/JIRA]] |
| Hosein, Tahmasebi | `mhtahmasebi` | Mobile | Mobile development docs |
| Milad | `milad` | Mobile | Mobile development docs |
| Masih, Mohammad, Kamran, Ziaii, Erfan, Shahrokh, Omid, Sina | various | **Backend** | [[../Filmnet/Backend/root/README]] |
| Saman, Navid, Amir | various | **Frontend** | [[../Filmnet/Frontend/root/README]] |

## Topic quick reference

| Intake topic | Primary team | Canonical vault paths |
| --- | --- | --- |
| **SSO**, partner login, OAuth | Frontend + Backend | [[Partner-SSO-Integrations]] · [[../Filmnet/Backend/subscriptions/SSO-And-Partner-Auth]] |
| **DONE**, Tapsi, Bale, Homa, OEM | Product + surface owner | [[Partner-Products-Index]] |
| Subscribe, payment, entitlement | Backend | [[../Filmnet/Backend/subscriptions/Entitlement-Flow]] · [[filmnet-vod-payment]] |
| Browse, catalog, API | Backend | [[../Filmnet/Backend/catalog-api/Client-API-Surface]] · [[scrat-scrat]] |
| CDN, playback, HLS, MP4 | Backend | [[../Filmnet/Backend/streaming-cdn/CDN-And-Playback]] |
| Continue watching, analytics | Backend | [[filmnet-vod-watchstat]] · [[neptune-user-activity]] |
| Consumer web (filmnet.ir) | Frontend | [[scrat-camila]] · [[../Filmnet/Frontend/consumer-web/README]] |
| TV web (tv.filmnet.ir) | Frontend | [[scrat-carla]] |
| Mobile app, KMP, Android, iOS | Mobile | [[../Filmnet/Mobile/New/README]] · [[scrat-indra]] (legacy) |
| Admin, CMS, Anil, Anouk | Frontend | [[../Filmnet/Frontend/admin/README]] |
| Deprecated / legacy code | Backend | [[Deprecated-Services-Map]] |
| Business model, surfaces | Business | [[Filmnet-Business-Overview]] · [[Filmnet-System-Map]] |
| Deep product context | Business / General | `References/Filmnet-KB/product-KB/product-surfaces.md` |

## Acronyms intake recognizes

`SSO` · `CDN` · `VAST` · `API` · `OTP` · `UGC` · `KMP` · `FS` (Filmnet Jira project)

## Products intake recognizes

`DONE` · `Tapsi` · `Bale` · `Homa` · `Camila` · `Carla` · `Indra`

## 9-section Jira template

Intake drafts use the SOUL template: Objective · Specifications · Design · Acceptance criteria · Test scenarios · Dependencies · Out of scope · Open questions · Related links.

**Rule:** Merge KB facts into Objective/Specifications; only list **gaps** in `open_questions`.

## Maintainer refresh (operator machine with git access)

```bash
./run.sh backend-scan --force
./run.sh frontend-scan --force
./run.sh backend-vault-docs
./run.sh frontend-vault-docs
./run.sh business-map --no-llm
```

Consumers pull updated `vault/` — no clone step on their Mac.

## See also

- [[Partner-SSO-Integrations]] · [[Partner-Products-Index]]
- [[../Filmnet/Backend/root/README]] · [[../Filmnet/Frontend/root/README]]
- AI-OPS: `docs/CLIO_VAULT_GATEWAY.md` (intake multi-lane retrieval)
