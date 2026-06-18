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
  - "Entitlement flow"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: subscriptions
source_repo: clio
source_path: backend-vault-docs/subscriptions/Entitlement-Flow.md
source_sha: 74ebdd985bf638e6c90e696d9ac4aabc88fa1503acda3466dccd50e46545391a
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Entitlement & payment flow (scan-inferred)

High-level path from package selection to playable content. Confirm with subscription and payment owners before migrations.

```mermaid
flowchart LR
  Client[Camila / Indra / KMP] --> Scrat[scrat/scrat API]
  Scrat --> Subs[neptune/subscriptions]
  Scrat --> Pay[filmnet-vod/payment]
  Subs --> Pay
  Pay --> Entitled[Entitled catalog]
  Entitled --> CDN[neptune/cdn-manager]
```

## Key repos

### `neptune/subscriptions`
- Vault: [[neptune-subscriptions]] · `References/Business/Codebase/neptune-subscriptions.md`
- Entrypoints: `src/Presentation/Subscription.Api.Internal/Program.cs`, `src/Presentation/Subscription.Web/Program.cs`, `src/Presentation/Subscription.Api/Program.cs`, `src/Presentation/Subscription.Mock/Program.cs`
- Talks to: `filmnet-vod/payment`, `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`, `neptune/user-activity`

### `filmnet-vod/payment`
- Vault: [[filmnet-vod-payment]] · `References/Business/Codebase/filmnet-vod-payment.md`
- Entrypoints: `Filmnet.VOD.Payment.Api/Program.cs`, `Filmnet.VOD.Payment.Worker.Withdrawer/Program.cs`, `Filmnet.VOD.Payment.Tara.Web/Program.cs`, `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/Program.cs`
- Talks to: `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`, `neptune/subscriptions`, `neptune/user-activity`

### `filmnet-vod/filmnet.vod.subscription`
- Vault: [[filmnet-vod-filmnet-vod-subscription]] · `References/Business/Codebase/filmnet-vod-filmnet-vod-subscription.md`
- Entrypoints: `src/Presentation/Api/Program.cs`
- Talks to: `filmnet-vod/payment`, `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`, `neptune/subscriptions`

> **Legacy signals:** `filmnet-vod/payment` has 8 deprecation markers.
