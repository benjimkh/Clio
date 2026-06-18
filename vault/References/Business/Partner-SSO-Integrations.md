---
tags:
  - filmnet
  - business
  - intake
  - sso
  - authentication
  - partners
categories:
  - references
  - business
aliases:
  - "Partner SSO"
  - "SSO integrations"
  - "Single sign-on"
created: 2026-06-18
cssclasses:
  - clio-native
  - business-intel
topic: partners
source_repo: clio
synced_at: 2026-06-18T14:00:00+00:00
clio_mirror: false
---

# Partner SSO integrations

**SSO (Single Sign-On)** lets users authenticate through a **partner** (Tapsi, Bale, OEM store, or product-named channels like **DONE**) and receive Filmnet session + subscription entitlement without a separate Filmnet password flow.

Intake keyword: **SSO** · **authentication** · **subscription** · **payment** · **partner**

## Architecture (happy path)

```mermaid
sequenceDiagram
  participant User
  participant Client as Camila / Indra / KMP
  participant Scrat as scrat/scrat
  participant Pay as filmnet-vod/payment
  participant Subs as neptune/subscriptions
  User->>Client: Login via partner SSO
  Client->>Scrat: OAuth callback / session
  Scrat->>Pay: SSO subscription provisioning (async/cron)
  Pay->>Subs: Create/update entitlement
  Subs-->>Client: HasActiveSubscription
```

## Surfaces & routes

| Surface | Repo | SSO notes |
| --- | --- | --- |
| Consumer web | `scrat/camila` | Routes `/sso/tapsi`, `/sso/bale`; `CacheProvider` SSO flags — **do not** use sessionStorage-only session binding |
| Android legacy | `scrat/indra` | OEM flavors (Homa/Huma, Cafe Bazaar, …) — store channel not always same as SSO web |
| KMP | Filmnet-KMP | Replacement path for mobile; confirm which SSO partners are in scope |
| TV web | `scrat/carla` | Simpler surface — confirm if partner SSO applies |

## Backend ownership

| Concern | Repo | Evidence in vault |
| --- | --- | --- |
| SSO subscription worker / cron | `filmnet-vod/payment` | `SSOSubscription:*`, `ExecuteReadSSOAndCreateSubscriptionCron` in [[filmnet-vod-payment]] |
| Plan & entitlement | `neptune/subscriptions` | [[neptune-subscriptions]] · [[../Filmnet/Backend/subscriptions/Entitlement-Flow]] |
| Login/session API | `scrat/scrat` | [[scrat-scrat]] — login, register, SSO, logout routes |
| Bale entry bot | `filmnet-vod/filmnet-bot` | Contact capture → WebApp link |

## Confirmed web partners (historical)

| Partner | Callback | Intake labels hint |
| --- | --- | --- |
| **Tapsi** | `/sso/tapsi` | `partner-tapsi`, `sso`, `team-frontend` |
| **Bale** | `/sso/bale` | `partner-bale`, `sso` |
| **DONE** | TBD — see [[Partner-Products-Index#DONE]] | `partner-done`, `sso` — **confirm product definition** |

## Common failure modes (for intake specs)

| Symptom | Likely layer | Spec should ask |
| --- | --- | --- |
| Logged out on every **new browser tab** | Camila client | Fix sessionStorage vs localStorage SSO gate |
| Login succeeds, **no subscription** | payment cron / Subs | Staging keys, cron logs, plan mapping |
| OAuth **state** mismatch | Camila + partner config | Redirect URI allowlist |
| Works on web, not on app | Wrong surface owner | Mobile vs Frontend vs Backend |

## Jira intake checklist

1. **Partner name** (DONE / Tapsi / Bale / Homa / other)
2. **Surface** (Camila, Indra, KMP, Carla)
3. **Symptom** (login, entitlement, regression, new integration)
4. **Environment** (staging vs production)
5. **Assignee team** — use [[Intake-Knowledge-Index#Team routing]]

## See also

- [[../Filmnet/Backend/subscriptions/SSO-And-Partner-Auth]]
- [[Partner-Products-Index]] · [[Intake-Knowledge-Index]]
- [[../Filmnet/Mobile/development/FILMNET_WEB_REWRITE_PLAN]] (SSO new-tab bug)
- Filmnet-KB: `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-payment.md`
