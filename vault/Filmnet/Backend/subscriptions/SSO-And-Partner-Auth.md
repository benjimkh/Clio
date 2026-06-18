---
tags:
  - filmnet
  - backend
  - subscriptions
categories:
  - teams
  - backend
  - subscriptions
aliases:
  - "SSO and partner auth"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: subscriptions
source_repo: clio
source_path: backend-vault-docs/subscriptions/SSO-And-Partner-Auth.md
source_sha: 9c7081230ad4283da30992afa06d94be34ab822dbef824afe013f56b84e95311
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# SSO & partner authentication

How **third-party and OEM partners** authenticate Filmnet users and attach **subscription entitlement**. Tier-1 vault synthesis — validate active partners with product before cutover.

## Intake routing (Jira tasks)

| Topic | Primary owner | Vault start |
| --- | --- | --- |
| Partner SSO login (web) | **Frontend** (Camila) + **Backend** payment | [[Partner-SSO-Integrations]] · this note |
| SSO subscription creation / cron | **Backend** `filmnet-vod/payment` | [[filmnet-vod-payment]] · [[Service-filmnet-vod-payment]] |
| Entitlement after SSO | **Backend** `neptune/subscriptions` | [[neptune-subscriptions]] · [[Entitlement-Flow]] |
| Mobile / KMP SSO or OEM flavor | **Mobile** | [[../Mobile/development/INTAKE-ROUTING]] |
| New partner (DONE, Tapsi, Bale, Homa, …) | **Product** + affected surface | [[Partner-Products-Index]] |

## Known partner SSO surfaces (production history)

| Partner | Client surface | Callback / route (web) | Backend touchpoints |
| --- | --- | --- | --- |
| **Tapsi** | Camila (`scrat/camila`) | `/sso/tapsi` | `scrat/scrat` auth · `filmnet-vod/payment` SSO worker |
| **Bale** | Camila | `/sso/bale` | Same; Bale bot via `filmnet-vod/filmnet-bot` |
| **Homa / Huma** | Android OEM (`scrat/indra`, KMP) | Store flavor | Standard entitlement path |
| **DONE** | Confirm with product | TBD — partner/OEM SSO | [[Partner-Products-Index#DONE]] |

## Backend services

### `filmnet-vod/payment`

- Vault: [[filmnet-vod-payment]] · `References/Business/Codebase/filmnet-vod-payment.md`
- Config: `SSOSubscription:*`, `CronExpressions:ExecuteReadSSOAndCreateSubscriptionCron`
- SSO subscription cron provisions Neptune subscription rows

### `neptune/subscriptions`

- Vault: [[neptune-subscriptions]] · `References/Business/Codebase/neptune-subscriptions.md`
- Plan/discount policy and entitlement after payment or SSO provisioning

### `scrat/scrat`

- Vault: [[scrat-scrat]] · `References/Business/Codebase/scrat-scrat.md`
- Client auth, login/register/SSO routes for web and apps

## Web client rules (Camila)

- SSO callbacks: `/sso/tapsi`, `/sso/bale` — validate OAuth **state**
- Do not gate SSO on `sessionStorage` alone (new-tab logout bug on Camila)
- Scan: [[scrat-camila]]

## Typical journey

Partner/OEM login → callback → scrat session → payment SSO worker → subscriptions entitlement → playback allowed.

## Intake open questions

Partner name, client surface, symptom, staging vs production keys.

## See also

- [[Partner-SSO-Integrations]] · [[Partner-Products-Index]] · [[Intake-Knowledge-Index]]
- [[Journey-Subscribe]] · [[Entitlement-Flow]]
