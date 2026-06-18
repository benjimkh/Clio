---
tags:
  - filmnet
  - business
  - codebase
  - scrat
  - develop
categories:
  - references
  - business
aliases:
  - "Backend scan: scrat/scrat"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: scrat/scrat
backend_vault_slug: scrat-scrat
backend_local_path: /Users/benji/Desktop/Develop/backend/scrat/scrat
---

# Backend scan: scrat/scrat

## Repository

- URL: `https://git.scratnet.com/scrat/scrat`
- Local path: `/Users/benji/Desktop/Develop/backend/scrat/scrat`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `762df8b97d5d`
- Files scanned (cap): 1372

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `scrat/scrat` |
| Local clone | `/Users/benji/Desktop/Develop/backend/scrat/scrat` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/scrat/scrat` |
| Branch | `develop` |
| Commit | `762df8b97d5d` |
| Vault scan | `References/Business/Codebase/scrat-scrat.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/scrat-scrat.md` |
| Deep analyze | `./run.sh backend-analyze scrat/scrat` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/scrat-scrat.md`

### Cross-repo codebases
- `filmnet-vod/payment` → `References/Business/Codebase/filmnet-vod-payment.md`
- `filmnet-vod/watchstat` → `References/Business/Codebase/filmnet-vod-watchstat.md`
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/edge-manager` → `References/Business/Codebase/neptune-edge-manager.md`
- `neptune/notification-management` → `References/Business/Codebase/neptune-notification-management.md`
- `neptune/precache-manager` → `References/Business/Codebase/neptune-precache-manager.md`
- `neptune/subscriptions` → `References/Business/Codebase/neptune-subscriptions.md`
- `neptune/user-activity` → `References/Business/Codebase/neptune-user-activity.md`
- `neptune/vast` → `References/Business/Codebase/neptune-vast.md`
- `scrat/recommendation-system` → `References/Business/Codebase/scrat-recommendation-system.md`

### Auto-learn (Clio)

When chat/graph answers are thin, Clio:
1. Resolves **Repo ID** / **Local clone** from this section
2. Reads controllers, gRPC, and `.proto` from the clone
3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note

## Technology

- C#: 1289 files
- JSON: 28 files
- YAML: 2 files
- SQL: 1 files

## Solution / projects

- `Scrat.sln`

### Projects
- `toys/ElasticImportTest/ElasticSynchronizer.csproj`
- `toys/Seed.SDK/Seed.SDK.csproj`
- `toys/ImdbCrawlerComsumer.Test/ImdbCrawlerComsumer.Test.csproj`
- `CopyElastic/CopyElastic.csproj`
- `src/Abstraction/Abstraction.csproj`
- `src/WebSocket/WebSocket.csproj`
- `src/AsyncJob.Common/AsyncJob.Common.csproj`
- `src/Data.EntityFramework/Data.EntityFramework.csproj`
- `src/AccessToken.Common.Messages/AccessToken.Common.Messages.csproj`
- `src/Services.AccessToken/Services.AccessToken.csproj`
- `src/Services.OtpService/Services.OtpService.csproj`
- `src/AsyncJob.Consumers/AsyncJob.Consumers.csproj`
- `src/Services.AccessToken.AspCore/Services.AccessToken.AspCore.csproj`
- `src/Common/Common.csproj`
- `src/Services.Abstractions/Services.Abstractions.csproj`
- `src/Services.UserActivity/Services.UserActivity.csproj`
- `src/offlinetask/CronJob.Jobs/CronJob.Jobs.csproj`
- `src/offlinetask/CronJob.Runner/CronJob.Runner.csproj`
- `src/offlinetask/CronJob.HostedService/CronJob.HostedService.csproj`
- `src/JwtHelpers/JwtHelpers.csproj`
- `src/Api.Public/Api.Public.csproj`
- `src/AccessToken.Common/AccessToken.Common.csproj`
- `src/Services.AlternativeImage/Services.AlternativeImage.csproj`
- `src/Synchronizer/Synchronizer.csproj`
- `src/RedisConnectionManager/RedisConnectionManager.csproj`
- `src/AsyncJobHelper.RabbitMQ/AsyncJobHelper.RabbitMQ.csproj`
- `src/Api.Internal/Api.Internal.csproj`
- `src/AsyncJob.Runner/AsyncJob.Runner.csproj`
- `src/Cdcooper.Consumers/Cdcooper.Consumers.csproj`
- `src/Services/Services.csproj`
- `src/Data.Wrapper/Data.Wrapper.csproj`
- `src/Data.Elastic/Data.Elastic.csproj`
- `src/Utility/Utility.csproj`
- `src/NeptuneMessagesConsumers/NeptuneMessagesConsumers.csproj`

## Entrypoints

- `toys/ElasticImportTest/Program.cs`
- `toys/ImdbCrawlerComsumer.Test/Program.cs`
- `CopyElastic/Program.cs`
- `src/WebSocket/Program.cs`
- `src/offlinetask/CronJob.Runner/Program.cs`
- `src/Api.Public/Program.cs`
- `src/Synchronizer/Program.cs`
- `src/Api.Internal/Program.cs`
- `src/AsyncJob.Runner/Program.cs`

## Infrastructure signals

- sqlserver: 4 mention(s)
- consul: 4 mention(s)
- entityframework: 4 mention(s)
- rabbitmq: 2 mention(s)
- elasticsearch: 2 mention(s)
- sentry: 2 mention(s)
- redis: 1 mention(s)

## Docker

- `toys/ElasticImportTest/ci/Dockerfile`
- `src/WebSocket/ci/Dockerfile`
- `src/offlinetask/CronJob.Runner/ci/Dockerfile`
- `src/Api.Public/ci/Dockerfile`
- `src/Synchronizer/ci/Dockerfile`
- `src/Api.Internal/ci/Dockerfile`
- `src/AsyncJob.Runner/ci/Dockerfile`

## Cross-repo references

- `filmnet-vod/payment`
- `filmnet-vod/watchstat`
- `neptune/cdn-manager`
- `neptune/edge-manager`
- `neptune/notification-management`
- `neptune/precache-manager`
- `neptune/subscriptions`
- `neptune/user-activity`
- `neptune/vast`
- `scrat/recommendation-system`
## Deprecated / legacy signals

Tier-1 detection: `[Obsolete]`, legacy folders/projects, deprecation comments, config flags.

| Kind | Symbol / hint | File | Related repos |
| --- | --- | --- | --- |
| deprecation_comment | [Obsolete("Use CinemaOnline", true)] | `toys/Seed.SDK/Enum/PaymentGateway.cs`:34 | `filmnet-vod/payment` |
| legacy_symbol | LegacyUsed | `toys/Seed.SDK/Enum/SeedCode.cs`:39 | — |
| csharp_obsolete | Obsolete | `src/WebSocket/Configurations/AccessTokeConfiguration.cs`:15 | — |
| deprecation_comment | [Obsolete] | `src/WebSocket/Configurations/AccessTokeConfiguration.cs`:15 | — |
| csharp_obsolete | Obsolete | `src/WebSocket/Configurations/AccessTokeConfiguration.cs`:17 | — |
| deprecation_comment | [Obsolete] | `src/WebSocket/Configurations/AccessTokeConfiguration.cs`:17 | — |
| legacy_symbol | LegacyInternalSearch | `src/AsyncJob.Common/Enum/SearchSource.cs`:11 | — |
| csharp_obsolete | Obsolete | `src/Services.AccessToken/Model/UserSessionPayload.cs`:21 | — |
| deprecation_comment | [Obsolete] | `src/Services.AccessToken/Model/UserSessionPayload.cs`:21 | — |
| csharp_obsolete | Obsolete | `src/Api.Public/Configurations/ApiConfiguration.cs`:13 | — |
| deprecation_comment | [Obsolete] | `src/Api.Public/Configurations/ApiConfiguration.cs`:13 | — |
| csharp_obsolete | Obsolete | `src/Api.Public/Configurations/ApiConfiguration.cs`:41 | — |
| deprecation_comment | [Obsolete] | `src/Api.Public/Configurations/ApiConfiguration.cs`:41 | — |
| csharp_obsolete | Obsolete | `src/Api.Public/Configurations/ApiConfiguration.cs`:43 | — |
| deprecation_comment | [Obsolete] | `src/Api.Public/Configurations/ApiConfiguration.cs`:43 | — |
| csharp_obsolete | Obsolete | `src/Api.Public/Configurations/ApiConfiguration.cs`:45 | — |
| deprecation_comment | //[Obsolete] | `src/Api.Public/Configurations/ApiConfiguration.cs`:45 | — |
| csharp_obsolete | Obsolete | `src/Api.Public/Configurations/ApiConfiguration.cs`:47 | `filmnet-vod/payment` |
| deprecation_comment | //[Obsolete] | `src/Api.Public/Configurations/ApiConfiguration.cs`:47 | `filmnet-vod/payment` |
| csharp_obsolete | Obsolete | `src/Api.Public/Configurations/ApiConfiguration.cs`:58 | — |
| deprecation_comment | [Obsolete] | `src/Api.Public/Configurations/ApiConfiguration.cs`:58 | — |
| legacy_symbol | LegacyUsed | `src/Api.Public/Enum/ScratCode.cs`:43 | — |
| legacy_symbol | LegacyUsed | `src/Api.Public/Enum/ScratCode.cs`:250 | `scrat/recommendation-system` |
| csharp_obsolete | Use Width | `src/Api.Public/Models/GetMp4UrlResponse.cs`:39 | — |
| deprecation_comment | [Obsolete("Use Width")] | `src/Api.Public/Models/GetMp4UrlResponse.cs`:39 | — |

_+ 6 more — see [[Deprecated-Services-Map]]._


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
