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
  - "Subscriptions & billing"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: subscriptions
source_repo: clio
source_path: backend-vault-docs/subscriptions/README.md
source_sha: 74ee454aea0868bc3cf1061bb0d6c1457f53407af8a39d8760774a761303e7ca
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Subscriptions & billing

Subscription packages, payment gateways, discount policies, and entitlement checks that unlock catalog content on Filmnet.ir and apps.

## Filmnet journeys served

- Subscribe / rent — packages and payment (`filmnet-vod/payment`)
- Partner SSO — Tapsi, Bale, Homa/OEM channels (`SSO-And-Partner-Auth`)
- Plan-specific discounts and legacy GUID compatibility (`neptune/subscriptions`)
- VOD subscription edge APIs (`filmnet-vod/filmnet.vod.subscription`)

## Repositories

| Repo | Domain | Branch | Entrypoints | Vault scan |
| --- | --- | --- | --- | --- |
| `neptune/subscriptions` | Subscription & entitlement | `develop` | `Program.cs`, `Program.cs` | [[neptune-subscriptions]] · `References/Business/Codebase/neptune-subscriptions.md` |
| `filmnet-vod/filmnet.vod.subscription` | Subscription & entitlement (VOD) | `develop` | `Program.cs` | [[filmnet-vod-filmnet-vod-subscription]] · `References/Business/Codebase/filmnet-vod-filmnet-vod-subscription.md` |
| `filmnet-vod/payment` | Payment & billing | `develop` | `Program.cs`, `Program.cs` | [[filmnet-vod-payment]] · `References/Business/Codebase/filmnet-vod-payment.md` |

## Related

- [[../root/README|Backend hub]]
- [[../architecture/Product-Model-Backend]]
- [[Filmnet-System-Map]]
