---
tags:
  - filmnet
  - business
  - codebase
  - deprecated
  - develop
categories:
  - references
  - business
aliases:
  - "Deprecated services & legacy logic"
created: 2026-06-14
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-14T19:14:21+00:00
clio_mirror: false
---

# Deprecated services & legacy logic

Cross-repo map from tier-1 backend scans (`develop` default · `main` where configured in `config/backend_repos.yaml`).

## Summary

- Repos scanned: **17**
- Deprecation signals: **63**
- Cross-repo relations: **11**

See per-repo detail in `References/Business/Codebase/*.md`.

## By repository

| Repo | Branch | Signals | Top kinds | Vault scan |
| --- | --- | --- | --- | --- |
| `filmnet-vod/edge-monitoring` | `main` | 0 | — | `References/Business/Codebase/filmnet-vod-edge-monitoring.md` |
| `filmnet-vod/filmnet-bot` | `develop` | 0 | — | `References/Business/Codebase/filmnet-vod-filmnet-bot.md` |
| `filmnet-vod/filmnet.vod.subscription` | `develop` | 0 | — | `References/Business/Codebase/filmnet-vod-filmnet-vod-subscription.md` |
| `filmnet-vod/filmnetvodtools` | `develop` | 2 | deprecation_comment | `References/Business/Codebase/filmnet-vod-filmnetvodtools.md` |
| `filmnet-vod/iplocator` | `develop` | 0 | — | `References/Business/Codebase/filmnet-vod-iplocator.md` |
| `filmnet-vod/payment` | `develop` | 7 | deprecation_comment, legacy_symbol | `References/Business/Codebase/filmnet-vod-payment.md` |
| `filmnet-vod/thirdpartydataservice` | `develop` | 0 | — | `References/Business/Codebase/filmnet-vod-thirdpartydataservice.md` |
| `filmnet-vod/watchstat` | `develop` | 0 | — | `References/Business/Codebase/filmnet-vod-watchstat.md` |
| `neptune/cdn-manager` | `develop` | 5 | csharp_obsolete, deprecation_comment | `References/Business/Codebase/neptune-cdn-manager.md` |
| `neptune/edge-manager` | `main` | 0 | — | `References/Business/Codebase/neptune-edge-manager.md` |
| `neptune/notification-management` | `develop` | 2 | csharp_obsolete, deprecation_comment | `References/Business/Codebase/neptune-notification-management.md` |
| `neptune/precache-manager` | `main` | 0 | — | `References/Business/Codebase/neptune-precache-manager.md` |
| `neptune/subscriptions` | `develop` | 16 | deprecation_comment, legacy_symbol | `References/Business/Codebase/neptune-subscriptions.md` |
| `neptune/user-activity` | `develop` | 0 | — | `References/Business/Codebase/neptune-user-activity.md` |
| `neptune/vast` | `develop` | 0 | — | `References/Business/Codebase/neptune-vast.md` |
| `scrat/recommendation-system` | `develop` | 0 | — | `References/Business/Codebase/scrat-recommendation-system.md` |
| `scrat/scrat` | `develop` | 31 | csharp_obsolete, deprecation_comment, legacy_symbol | `References/Business/Codebase/scrat-scrat.md` |

## Signals (sample)

- **neptune/subscriptions** · `legacy_symbol` · LegacyUsed · `src/Application/Subscription.Application.Contract/Subscription/SamanGateway/SeedCode.cs`:44 · related: —
- **neptune/subscriptions** · `legacy_symbol` · LegacyUsed · `src/Application/Subscription.Application.Contract/SubscriptionData/SamanGateway/SeedCode.cs`:44 · related: —
- **neptune/subscriptions** · `deprecation_comment` · Compatibility rule: legacy GUID entries must be interpreted as selected plans th · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/requirements.md`:123 · related: —
- **neptune/subscriptions** · `deprecation_comment` · - The payment service must parse `AvailableSubscriptionPlans` in both the legacy · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/requirements.md`:247 · related: `filmnet-vod/payment`
- **neptune/subscriptions** · `deprecation_comment` · - `HasAnyValidSubscriptionPlan()` must return `true` for policies with the new o · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/requirements.md`:248 · related: `filmnet-vod/payment`
- **neptune/subscriptions** · `deprecation_comment` · - `HasAnyValidSubscriptionPlan()` returns `true` when `AvailableSubscriptionPlan · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/validation.md`:92 · related: —
- **neptune/subscriptions** · `deprecation_comment` · - Calling `CalculateDiscountPrice(planId, price)` for a legacy bare-GUID entry ( · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/validation.md`:105 · related: —
- **neptune/subscriptions** · `deprecation_comment` · - Verified `DiscountPolicySubscriptionPlanJsonConverter` parses the legacy bare- · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/plan.md`:237 · related: —
- **neptune/subscriptions** · `deprecation_comment` · - `HasAnyValidSubscriptionPlan()` continues to return `true` for policies with t · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/plan.md`:263 · related: —
- **neptune/subscriptions** · `deprecation_comment` · - Added `DiscountPolicySubscriptionPlanJsonHelper` static class in `Filmnet.VOD. · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/plan.md`:270 · related: —
- **neptune/subscriptions** · `deprecation_comment` · - Added `DiscountPolicySubscriptionPlanJsonHelperTests` with 8 test cases coveri · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/plan.md`:277 · related: `filmnet-vod/payment`
- **neptune/subscriptions** · `deprecation_comment` · - Added `DiscountPolicyServiceTests` with 11 test cases covering: `HasAnyValidSu · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/plan.md`:278 · related: —
- **neptune/subscriptions** · `deprecation_comment` · - Legacy policies with bare-GUID entries continue to use the policy-level `Value · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/plan.md`:294 · related: —
- **neptune/subscriptions** · `deprecation_comment` · - Added `DiscountPolicyCalculateDiscountPriceTests` in `Filmnet.VOD.Payment.Appl · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/plan.md`:301 · related: `filmnet-vod/payment`
- **neptune/subscriptions** · `deprecation_comment` · - All changes are forward-compatible standalone: until `Subscription.Api` ships  · `src/Presentation/Subscription.Api.Internal/specs/FS-1635-20260518-plan-specific-discount-codes/plan.md`:364 · related: `filmnet-vod/payment`
- **neptune/subscriptions** · `deprecation_comment` · /// TicketId. Accepts either "id" (legacy {id, title} shape) or · `src/Presentation/Subscription.Api.Internal/Models/CinemaOnline/TicketDiscountPolicyViewModel.cs`:31 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete("Use CinemaOnline", true)] · `toys/Seed.SDK/Enum/PaymentGateway.cs`:34 · related: `filmnet-vod/payment`
- **scrat/scrat** · `legacy_symbol` · LegacyUsed · `toys/Seed.SDK/Enum/SeedCode.cs`:39 · related: —
- **scrat/scrat** · `csharp_obsolete` · Obsolete · `src/WebSocket/Configurations/AccessTokeConfiguration.cs`:15 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete] · `src/WebSocket/Configurations/AccessTokeConfiguration.cs`:15 · related: —
- **scrat/scrat** · `csharp_obsolete` · Obsolete · `src/WebSocket/Configurations/AccessTokeConfiguration.cs`:17 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete] · `src/WebSocket/Configurations/AccessTokeConfiguration.cs`:17 · related: —
- **scrat/scrat** · `legacy_symbol` · LegacyInternalSearch · `src/AsyncJob.Common/Enum/SearchSource.cs`:11 · related: —
- **scrat/scrat** · `csharp_obsolete` · Obsolete · `src/Services.AccessToken/Model/UserSessionPayload.cs`:21 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete] · `src/Services.AccessToken/Model/UserSessionPayload.cs`:21 · related: —
- **scrat/scrat** · `csharp_obsolete` · Obsolete · `src/Api.Public/Configurations/ApiConfiguration.cs`:13 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete] · `src/Api.Public/Configurations/ApiConfiguration.cs`:13 · related: —
- **scrat/scrat** · `csharp_obsolete` · Obsolete · `src/Api.Public/Configurations/ApiConfiguration.cs`:41 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete] · `src/Api.Public/Configurations/ApiConfiguration.cs`:41 · related: —
- **scrat/scrat** · `csharp_obsolete` · Obsolete · `src/Api.Public/Configurations/ApiConfiguration.cs`:43 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete] · `src/Api.Public/Configurations/ApiConfiguration.cs`:43 · related: —
- **scrat/scrat** · `csharp_obsolete` · Obsolete · `src/Api.Public/Configurations/ApiConfiguration.cs`:45 · related: —
- **scrat/scrat** · `deprecation_comment` · //[Obsolete] · `src/Api.Public/Configurations/ApiConfiguration.cs`:45 · related: —
- **scrat/scrat** · `csharp_obsolete` · Obsolete · `src/Api.Public/Configurations/ApiConfiguration.cs`:47 · related: `filmnet-vod/payment`
- **scrat/scrat** · `deprecation_comment` · //[Obsolete] · `src/Api.Public/Configurations/ApiConfiguration.cs`:47 · related: `filmnet-vod/payment`
- **scrat/scrat** · `csharp_obsolete` · Obsolete · `src/Api.Public/Configurations/ApiConfiguration.cs`:58 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete] · `src/Api.Public/Configurations/ApiConfiguration.cs`:58 · related: —
- **scrat/scrat** · `legacy_symbol` · LegacyUsed · `src/Api.Public/Enum/ScratCode.cs`:43 · related: —
- **scrat/scrat** · `legacy_symbol` · LegacyUsed · `src/Api.Public/Enum/ScratCode.cs`:250 · related: `scrat/recommendation-system`
- **scrat/scrat** · `csharp_obsolete` · Use Width → _Width_ · `src/Api.Public/Models/GetMp4UrlResponse.cs`:39 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete("Use Width")] · `src/Api.Public/Models/GetMp4UrlResponse.cs`:39 · related: —
- **scrat/scrat** · `csharp_obsolete` · use categories/filters and client/startup-info instead, only kept for IOS and Ol → _categories_ · `src/Api.Public/Controllers/ClientConfigurationsController.cs`:27 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete("use categories/filters and client/startup-info instead, only kept for · `src/Api.Public/Controllers/ClientConfigurationsController.cs`:27 · related: —
- **scrat/scrat** · `csharp_obsolete` · use categories/filters and client/startup-info instead, only kept for IOS and Ol → _categories_ · `src/Api.Public/Controllers/ClientConfigurationsController.cs`:59 · related: —
- **scrat/scrat** · `deprecation_comment` · [Obsolete("use categories/filters and client/startup-info instead, only kept for · `src/Api.Public/Controllers/ClientConfigurationsController.cs`:59 · related: —
- **scrat/scrat** · `legacy_symbol` · LegacyEnumExtensions · `src/Api.Public/Services/CommunicateWithNeptuneService.cs`:38 · related: —
- **scrat/scrat** · `deprecation_comment` · //no longer using, will use redis instead · `src/AsyncJob.Runner/ServiceCollectionExtensions.cs`:85 · related: —
- **neptune/cdn-manager** · `deprecation_comment` · [Obsolete("Use Duration instead", false)] · `Internal.Api/Models/FileAnalyzeViewModel.cs`:25 · related: —
- **neptune/cdn-manager** · `deprecation_comment` · [Obsolete("Use Duration instead", false)] · `Internal.Api/Models/FileAnalyzeViewModel.cs`:54 · related: —
- **neptune/cdn-manager** · `deprecation_comment` · // ToDo - Refactor => Use GUID instead of long for client · `Internal.Api/Controllers/VideoFileController.cs`:123 · related: —
- **neptune/cdn-manager** · `csharp_obsolete` · Use Width → _Width_ · `src/Domain/Domain/VideoFile/Mp4EdgeUrl.cs`:24 · related: —
- **neptune/cdn-manager** · `deprecation_comment` · [Obsolete("Use Width")] · `src/Domain/Domain/VideoFile/Mp4EdgeUrl.cs`:24 · related: —
- **filmnet-vod/filmnetvodtools** · `deprecation_comment` · // To enable legacy code generation, change the value of the 'Code Generation St · `AC.TVN.SAAPA.REPOERTVIEWER/SaapaDB.Designer.cs`:2 · related: —
- **filmnet-vod/filmnetvodtools** · `deprecation_comment` · // property to 'Legacy ObjectContext'. This property is available in the Propert · `AC.TVN.SAAPA.REPOERTVIEWER/SaapaDB.Designer.cs`:3 · related: —
- **filmnet-vod/payment** · `legacy_symbol` · LegacyUsed · `Filmnet.VOD.Payment.Infrastructure/Enums/CommonTypes.cs`:75 · related: —
- **filmnet-vod/payment** · `deprecation_comment` · /// <paramref name="availableSubscriptionPlans"/> (both legacy GUID-array and ne · `Filmnet.Vod.Payment.Application.Contract/FilmnetSubscription/IDiscountPolicyService.cs`:18 · related: —
- **filmnet-vod/payment** · `deprecation_comment` · ///   <item>Legacy bare-GUID array: <c>["guid1","guid2"]</c></item> · `Filmnet.VOD.DB.Subscription/Extension/DiscountPolicySubscriptionPlanJsonHelper.cs`:10 · related: —
- **filmnet-vod/payment** · `deprecation_comment` · /// Legacy entries produce <see cref="DiscountPolicySubscriptionPlanEntry"/> rec · `Filmnet.VOD.DB.Subscription/Extension/DiscountPolicySubscriptionPlanJsonHelper.cs`:13 · related: —
- **filmnet-vod/payment** · `deprecation_comment` · // Legacy: bare GUID string · `Filmnet.VOD.DB.Subscription/Extension/DiscountPolicySubscriptionPlanJsonHelper.cs`:41 · related: —
- **filmnet-vod/payment** · `deprecation_comment` · //ExternalPaymentGateway is now obsolete; please use Pawny.Common.Enum.PaymentGa · `Filmnet.VOD.Payment.Common/Types/Enums.cs`:67 · related: —

_+ 3 more signals omitted._

## Cross-repo relations

- **Shared replacement** `width` across `neptune/cdn-manager`, `scrat/scrat`
- **Reference** `neptune/subscriptions` → `filmnet-vod/payment` (deprecation_comment: - The payment service must parse `AvailableSubscriptionPlans)
- **Reference** `neptune/subscriptions` → `filmnet-vod/payment` (deprecation_comment: - `HasAnyValidSubscriptionPlan()` must return `true` for pol)
- **Reference** `neptune/subscriptions` → `filmnet-vod/payment` (deprecation_comment: - Added `DiscountPolicySubscriptionPlanJsonHelperTests` with)
- **Reference** `neptune/subscriptions` → `filmnet-vod/payment` (deprecation_comment: - Added `DiscountPolicyCalculateDiscountPriceTests` in `Film)
- **Reference** `neptune/subscriptions` → `filmnet-vod/payment` (deprecation_comment: - All changes are forward-compatible standalone: until `Subs)
- **Reference** `scrat/scrat` → `filmnet-vod/payment` (deprecation_comment: [Obsolete("Use CinemaOnline", true)])
- **Reference** `scrat/scrat` → `filmnet-vod/payment` (csharp_obsolete: Obsolete)
- **Reference** `scrat/scrat` → `filmnet-vod/payment` (deprecation_comment: //[Obsolete])
- **Reference** `scrat/scrat` → `scrat/recommendation-system` (legacy_symbol: LegacyUsed)
- **Reference** `filmnet-vod/payment` → `neptune/subscriptions` (deprecation_comment: // Older subscriptions builds don't set the explicit outcome)

## Interpretation

- `[csharp_obsolete]` — C# `[Obsolete]` attribute; check replacement hint.
- `[legacy_path]` / `[legacy_project]` — folder or project name suggests sunset code path.
- `[cross_repo_reference]` — deprecated code mentions another backend repo (possible migration target).
- Tier-1 only — validate with owners before decommissioning.
