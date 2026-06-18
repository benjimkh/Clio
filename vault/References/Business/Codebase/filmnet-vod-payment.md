---
tags:
  - filmnet
  - business
  - codebase
  - filmnetvod
  - develop
categories:
  - references
  - business
aliases:
  - "Backend scan: filmnet-vod/payment"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: filmnet-vod/payment
backend_vault_slug: filmnet-vod-payment
backend_local_path: /Users/benji/Desktop/Develop/backend/filmnet-vod/payment
---

# Backend scan: filmnet-vod/payment

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/payment`
- Local path: `/Users/benji/Desktop/Develop/backend/filmnet-vod/payment`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `d8cf379a5293`
- Files scanned (cap): 693

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `filmnet-vod/payment` |
| Local clone | `/Users/benji/Desktop/Develop/backend/filmnet-vod/payment` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/filmnet-vod/payment` |
| Branch | `develop` |
| Commit | `d8cf379a5293` |
| Vault scan | `References/Business/Codebase/filmnet-vod-payment.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-payment.md` |
| Deep analyze | `./run.sh backend-analyze filmnet-vod/payment` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-payment.md`

### Cross-repo codebases
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/edge-manager` → `References/Business/Codebase/neptune-edge-manager.md`
- `neptune/notification-management` → `References/Business/Codebase/neptune-notification-management.md`
- `neptune/precache-manager` → `References/Business/Codebase/neptune-precache-manager.md`
- `neptune/subscriptions` → `References/Business/Codebase/neptune-subscriptions.md`
- `neptune/user-activity` → `References/Business/Codebase/neptune-user-activity.md`
- `neptune/vast` → `References/Business/Codebase/neptune-vast.md`
- `scrat/recommendation-system` → `References/Business/Codebase/scrat-recommendation-system.md`
- `scrat/scrat` → `References/Business/Codebase/scrat-scrat.md`

### Auto-learn (Clio)

When chat/graph answers are thin, Clio:
1. Resolves **Repo ID** / **Local clone** from this section
2. Reads controllers, gRPC, and `.proto` from the clone
3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note

## Technology

- C#: 518 files
- JSON: 31 files
- Protobuf: 6 files
- Markdown: 6 files
- JavaScript: 6 files
- YAML: 1 files
- SQL: 1 files

## Solution / projects

- `Filmnet.VOD.Payment.sln`

### Projects
- `Filmnet.VOD.Payment.Snapp/Filmnet.VOD.Payment.Snapp.csproj`
- `Filmnet.VOD.Payment.Infrastructure/Filmnet.VOD.Payment.Infrastructure.csproj`
- `Filmnet.Vod.Payment.Application.Contract/Filmnet.Vod.Payment.Application.Contract.csproj`
- `ThirdPartyHelper/ThirdPartyHelper.csproj`
- `Filmnet.VOD.Payment.Done/Filmnet.VOD.Payment.Done.csproj`
- `Filmnet.VOD.Payment.Domain.DB.Neptune_Subscription/Filmnet.VOD.Subscription.Domain.DB.Neptune_Subscription.csproj`
- `Filmnet.VandarClient/Filmnet.VOD.Payment.VandarClient.csproj`
- `Filmnet.VOD.DB.Subscription/Filmnet.VOD.DB.Subscription.csproj`
- `Filmnet.VOD.Payment.Digipay/Filmnet.VOD.Payment.Digipay.csproj`
- `Filmnet.VOD.Payment.Api/Filmnet.VOD.Payment.Api.csproj`
- `Filmnet.VOD.Subscription/Filmnet.VOD.Subscription.csproj`
- `Filmnet.AppSetting/Filmnet.AppSetting.csproj`
- `Filmnet.VOD.DB.Filmnet_Scrat/Filmnet.VOD.DB.Filmnet_Scrat.csproj`
- `Filmnet.VOD.Payment.OzoneCard/Filmnet.VOD.Payment.OzoneCard.csproj`
- `Filmnet.VOD.Payment.Saman/Filmnet.VOD.Payment.Saman.csproj`
- `Filmnet.VOD.Payment.Application.Tests/Filmnet.VOD.Payment.Application.Tests.csproj`
- `Filmnet.VOD.Payment.TaraClient/Filmnet.VOD.Payment.TaraClient.csproj`
- `Filmnet.VOD.DB/Filmnet.VOD.DB.csproj`
- `Filmnet.VOD.Payment.Common/Filmnet.VOD.Payment.Common.csproj`
- `Filmnet.VOD.Payment.Application/Filmnet.VOD.Payment.Application.csproj`
- `Filmnet.VOD.Payment.Worker.Withdrawer/Filmnet.VOD.Payment.Worker.Withdrawer.csproj`
- `Filmnet.VOD.Payment.Digipay.Tests/Filmnet.VOD.Payment.Digipay.Tests.csproj`
- `Filmnet.VOD.Payment.Tara.Web/Filmnet.VOD.Payment.Tara.Web.csproj`
- `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/Filmnet.VOD.Payment.Worker.CafeBazaar.csproj`
- `Filmnet.VOD.Payment.Web/Filmnet.VOD.Payment.Web.csproj`
- `Filmnet.VOD.Payment.Worker.Subscription/Filmnet.VOD.Payment.Worker.Subscription.csproj`
- `Domain/Filmnet.VOD.Payment/Filmnet.VOD.Payment.Domain.csproj`
- `Filmnet.VOD.Payment.Mellat/Filmnet.VOD.Payment.Mellat.csproj`

## Entrypoints

- `Filmnet.VOD.Payment.Api/Program.cs`
- `Filmnet.VOD.Payment.Worker.Withdrawer/Program.cs`
- `Filmnet.VOD.Payment.Tara.Web/Program.cs`
- `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/Program.cs`
- `Filmnet.VOD.Payment.Web/Program.cs`
- `Filmnet.VOD.Payment.Worker.Subscription/Program.cs`

## gRPC / Protobuf

- `Filmnet.VOD.Payment.Infrastructure/Protos/contract/NeptuneContract.proto`
- `Filmnet.VOD.Payment.Infrastructure/Protos/subscriptions/Subscriptions.proto`
- `Filmnet.VOD.Payment.Infrastructure/Protos/subscriptions/SubscriptionContract.proto`
- `Filmnet.VOD.Payment.Api/Protos/PaymentGrpc.proto`
- `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/Protos/Subscriptions.proto`
- `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/Protos/SubscriptionContract.proto`

Methods:
- `CreatePaymentRequest`
- `CreatePaymentTransaction`
- `CreateSubscription`
- `CreateSubscriptionWithInAppPurchase`
- `CreateSubscriptionWithThirdParty`
- `GetDoneTemporaryTokenBuy`
- `GetLastActiveSubscription`
- `GetPaymentActiveGateWays`
- `GetPaymentRemainingSubscription`
- `GetPaymentTransaction`
- `GetSubscription`
- `GetSubscriptionPlans`
- `GetSubscriptions`
- `GetVoucherSubscription`
- `HasActiveSubscription`
- `RedeemVoucherCode`
- `RegisterStorePurchase`
- `ValidateCode`

## HTTP routes (sample)

- `__about`
- `api/[controller]`
- `cancel/{id}`
- `exception/{versionString}`
- `info/{versionString}`
- `snappay/internalapi`
- `status/{id}`
- `token/{id}`
- `version`

## Infrastructure signals

- redis: 26 mention(s)
- elasticsearch: 4 mention(s)
- rabbitmq: 4 mention(s)
- consul: 4 mention(s)
- sentry: 2 mention(s)

## Docker

- `Filmnet.VOD.Payment.Api/ci/Dockerfile`
- `Filmnet.VOD.Payment.Worker.Withdrawer/ci/Dockerfile`
- `Filmnet.VOD.Payment.Tara.Web/ci/Dockerfile`
- `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/ci/Dockerfile`
- `Filmnet.VOD.Payment.Web/ci/Dockerfile`
- `Filmnet.VOD.Payment.Worker.Subscription/ci/Dockerfile`

## Cross-repo references

- `neptune/cdn-manager`
- `neptune/edge-manager`
- `neptune/notification-management`
- `neptune/precache-manager`
- `neptune/subscriptions`
- `neptune/user-activity`
- `neptune/vast`
- `scrat/recommendation-system`
- `scrat/scrat`
## Deprecated / legacy signals

Tier-1 detection: `[Obsolete]`, legacy folders/projects, deprecation comments, config flags.

| Kind | Symbol / hint | File | Related repos |
| --- | --- | --- | --- |
| legacy_symbol | LegacyUsed | `Filmnet.VOD.Payment.Infrastructure/Enums/CommonTypes.cs`:75 | — |
| deprecation_comment | /// <paramref name="availableSubscriptionPlans"/> (both legacy GUID-array and ne | `Filmnet.Vod.Payment.Application.Contract/FilmnetSubscription/IDiscountPolicyService.cs`:18 | — |
| deprecation_comment | ///   <item>Legacy bare-GUID array: <c>["guid1","guid2"]</c></item> | `Filmnet.VOD.DB.Subscription/Extension/DiscountPolicySubscriptionPlanJsonHelper.cs`:10 | — |
| deprecation_comment | /// Legacy entries produce <see cref="DiscountPolicySubscriptionPlanEntry"/> rec | `Filmnet.VOD.DB.Subscription/Extension/DiscountPolicySubscriptionPlanJsonHelper.cs`:13 | — |
| deprecation_comment | // Legacy: bare GUID string | `Filmnet.VOD.DB.Subscription/Extension/DiscountPolicySubscriptionPlanJsonHelper.cs`:41 | — |
| deprecation_comment | //ExternalPaymentGateway is now obsolete; please use Pawny.Common.Enum.PaymentGa | `Filmnet.VOD.Payment.Common/Types/Enums.cs`:67 | — |
| deprecation_comment | // Older subscriptions builds don't set the explicit outcome; fall back to the l | `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar/CafebazaarInAppConsumer.cs`:196 | `neptune/subscriptions` |


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._

### SSO & partner subscription (intake)

**Keywords:** SSO · authentication · partner · DONE · Tapsi · Bale · subscription

| Area | Detail |
| --- | --- |
| Config keys | `SSOSubscription:*`, `CronExpressions:ExecuteReadSSOAndCreateSubscriptionCron`, `GiftSubscription:*` |
| Role | Read partner SSO state, create/update Neptune subscription rows |
| Related repos | `neptune/subscriptions` (entitlement), `scrat/scrat` (client session) |
| Client surfaces | Camila `/sso/tapsi`, `/sso/bale` — see [[Partner-SSO-Integrations]] |
| Intake index | [[Intake-Knowledge-Index]] · [[../../Filmnet/Backend/subscriptions/SSO-And-Partner-Auth]] |
