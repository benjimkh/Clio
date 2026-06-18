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
  - "filmnet-vod/payment"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: subscriptions
source_repo: clio
source_path: backend-vault-docs/subscriptions/Service-filmnet-vod-payment.md
source_sha: 8e91b2c58a534bca64cc071b834c7e7b0291ab42b2d8054b4cd434f41cb144d8
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: filmnet-vod/payment
clio_mirror: false
---

# filmnet-vod/payment

**Domain:** Payment & billing · **Topic:** [[subscriptions/README|subscriptions]]

## Filmnet role

Payment gateways (Saman, Mellat, Digipay, Cafe Bazaar, …), transaction lifecycle, **HasActiveSubscription** checks before playback, and **SSO subscription** workers (`SSOSubscription:*`, `ExecuteReadSSOAndCreateSubscriptionCron`). See [[SSO-And-Partner-Auth]] · [[Partner-SSO-Integrations]].

## Tier-1 scan

- Full scan: [[filmnet-vod-payment]]
- Deep analyze: `./run.sh backend-analyze filmnet-vod/payment`

- Branch: `develop` · commit `d8cf379a5293`
- Languages: C#, JSON, Protobuf, Markdown, JavaScript, YAML
- Deprecation signals: 8 · see [[Deprecated-Services-Map]]

## Entrypoints

- `Filmnet.VOD.Payment.Api/Program.cs`
- `Filmnet.VOD.Payment.Worker.Withdrawer/Program.cs`
- `Filmnet.VOD.Payment.Tara.Web/Program.cs`
- `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/Program.cs`
- `Filmnet.VOD.Payment.Web/Program.cs`
- `Filmnet.VOD.Payment.Worker.Subscription/Program.cs`

## gRPC methods (sample)

- `Filmnet.VOD.Payment.Infrastructure/Protos/contract/NeptuneContract.proto`
- `Filmnet.VOD.Payment.Infrastructure/Protos/subscriptions/Subscriptions.proto`
- `Filmnet.VOD.Payment.Infrastructure/Protos/subscriptions/SubscriptionContract.proto`
- `Filmnet.VOD.Payment.Api/Protos/PaymentGrpc.proto`
- `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/Protos/Subscriptions.proto`
- `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/Protos/SubscriptionContract.proto`
- `CreatePaymentRequest`
- `CreatePaymentTransaction`
- `CreateSubscription`
- `CreateSubscriptionWithInAppPurchase`
- `CreateSubscriptionWithThirdParty`
- `GetDoneTemporaryTokenBuy`

## Related services

- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]
- `neptune/vast` → [[Service-neptune-vast]]
- `scrat/recommendation-system` → [[Service-scrat-recommendation-system]]
- `scrat/scrat` → [[Service-scrat-scrat]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
