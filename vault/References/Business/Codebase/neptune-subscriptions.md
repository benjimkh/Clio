---
tags:
  - filmnet
  - business
  - codebase
  - neptune
  - develop
categories:
  - references
  - business
aliases:
  - "Backend scan: neptune/subscriptions"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:53+00:00
clio_mirror: false
backend_repo_id: neptune/subscriptions
backend_vault_slug: neptune-subscriptions
backend_local_path: /Users/benji/Desktop/Develop/backend/neptune/subscriptions
---

# Backend scan: neptune/subscriptions

## Repository

- URL: `https://git.scratnet.com/neptune/subscriptions`
- Local path: `/Users/benji/Desktop/Develop/backend/neptune/subscriptions`
- Scan date: 2026-06-15
- Branch: `develop`
- Commit: `2fabc34096f1`
- Files scanned (cap): 1021

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `neptune/subscriptions` |
| Local clone | `/Users/benji/Desktop/Develop/backend/neptune/subscriptions` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/neptune/subscriptions` |
| Branch | `develop` |
| Commit | `2fabc34096f1` |
| Vault scan | `References/Business/Codebase/neptune-subscriptions.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/neptune-subscriptions.md` |
| Deep analyze | `./run.sh backend-analyze neptune/subscriptions` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/neptune-subscriptions.md`

### Cross-repo codebases
- `filmnet-vod/payment` → `References/Business/Codebase/filmnet-vod-payment.md`
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/edge-manager` → `References/Business/Codebase/neptune-edge-manager.md`
- `neptune/notification-management` → `References/Business/Codebase/neptune-notification-management.md`
- `neptune/precache-manager` → `References/Business/Codebase/neptune-precache-manager.md`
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

- C#: 910 files
- JSON: 27 files
- Markdown: 7 files
- JavaScript: 2 files
- YAML: 1 files

## Solution / projects

- `Neptune.Subscriptions.sln`
- `src/Presentation/Subscription.Api.Internal/Subscription.Api.Internal.sln`

### Projects
- `test/Subscription.Infrastructure.Test/Subscription.Infrastructure.Test.csproj`
- `test/Subscription.Api.Internal.Test/Subscription.Api.Internal.Test.csproj`
- `test/Subscription.Application.Subscribers.Test/Subscription.Application.Subscribers.Test.csproj`
- `test/Subscription.Web.Test/Subscription.Web.Test.csproj`
- `test/Neptune.MapsterGrpcMappers.Test/Neptune.MapsterGrpcMappers.Test.csproj`
- `test/Subscription.Application.Test/Subscription.Application.Test.csproj`
- `test/Subscription.Worker.Test/Subscription.Worker.Test.csproj`
- `test/Subscription.Application.Contract.Test/Subscription.Application.Contract.Test.csproj`
- `test/Subscription.Application.Queries.EF.Test/Subscription.Application.Queries.EF.Test.csproj`
- `test/Subscription.Api.Test/Subscription.Api.Test.csproj`
- `test/Subscription.Domain.Test/Subscription.Domain.Test.csproj`
- `MapsterHelper/Neptune.MapsterGrpcMappers/Neptune.MapsterGrpcMappers.csproj`
- `src/Application/Subscription.Application.Contract/Subscription.Application.Contract.csproj`
- `src/Application/Subscription.Application/Subscription.Application.csproj`
- `src/Application/Subscription.Application.Subscribers/Subscription.Application.Subscribers.csproj`
- `src/Application/Subscription.Application.Queries.EF/Subscription.Application.Queries.EF.csproj`
- `src/Infrastructure/Subscription.Infrastructure/Subscription.Infrastructure.csproj`
- `src/Domain/Subscription.Domain/Subscription.Domain.csproj`
- `src/Presentation/Subscription.Api.Internal/Subscription.Api.Internal.csproj`
- `src/Presentation/Subscription.Web/Subscription.Web.csproj`
- `src/Presentation/Subscription.Worker/Subscription.Worker.csproj`
- `src/Presentation/Subscription.Api/Subscription.Api.csproj`
- `src/Presentation/Subscription.Mock/Subscription.Mock.csproj`

## Entrypoints

- `src/Presentation/Subscription.Api.Internal/Program.cs`
- `src/Presentation/Subscription.Web/Program.cs`
- `src/Presentation/Subscription.Api/Program.cs`
- `src/Presentation/Subscription.Mock/Program.cs`

## Infrastructure signals

- redis: 14 mention(s)
- consul: 9 mention(s)
- rabbitmq: 7 mention(s)
- sentry: 4 mention(s)
- elasticsearch: 1 mention(s)

## Docker

- `src/Presentation/Subscription.Api.Internal/ci/Dockerfile`
- `src/Presentation/Subscription.Web/ci/Dockerfile`
- `src/Presentation/Subscription.Worker/ci/Dockerfile`
- `src/Presentation/Subscription.Api/ci/Dockerfile`

## Cross-repo references

- `filmnet-vod/payment`
- `neptune/cdn-manager`
- `neptune/edge-manager`
- `neptune/notification-management`
- `neptune/precache-manager`
- `neptune/user-activity`
- `neptune/vast`
- `scrat/recommendation-system`
- `scrat/scrat`

## README excerpt

# Subscription.Api.Internal
Internal REST API for subscription management and related back-office operations.

## Feature Titles

- Subscription management
- Subscription plans
- Subscription plan groups
- Subscription plan sub-plans
- Subscription plan visibility rules
- Subscription plan discounts
- Discount policies
- Discount code generation and export
- Voucher policies
- Voucher generation and export
- Cinema online tickets
- Cinema online ticket discount policies
- Cinema online ticket voucher policies
- Video content lookup
- Subscription statistics
- Subscription histogram reports
- Active users and active subscriptions reports
- API health checks
- API version and about information


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._

## Code-analyzed features

_Auto-analyzed from local clone (2026-06-15T15:27:11+00:00) · model 14B · `neptune/subscriptions`_

- **Public API**
  - Get subscription list by msisdn — Retrieves a list of cinema online tickets purchased by an MSISDN.
    - `src/Presentation/Subscription.Api.Internal/Controllers/CinemaOnlineController.cs`

- **Admin API**
  - Validate code — Validates a discount or voucher code.
    - `src/Presentation/Subscription.Api/GrpcServices/SubscriptionsGrpcService.cs`

- **Cinema Online**
  - Get user ticket status — Retrieves the status of a cinema ticket for a given video content and user.
    - `src/Presentation/Subscription.Api/GrpcServices/CinemaTicketGrpcService.cs`

- **Discount Policy**
  - Create discount policy — Creates a new discount policy for cinema online tickets.
    - `src/Presentation/Subscription.Api.Internal/Controllers/CinemaOnlineDiscountPolicyController.cs`

- **About Service**
  - Get info — Returns server information including process details.
    - `src/Presentation/Subscription.Api.GrpcServices/__AboutGrpcService.cs`

- **Subscriptions**
  - Validate discount — Validates a discount policy.
    - `src/Presentation/Subscription.Api.GrpcServices/SubscriptionsGrpcService.cs`
