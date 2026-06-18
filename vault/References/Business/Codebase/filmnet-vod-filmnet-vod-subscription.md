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
  - "Backend scan: filmnet-vod/filmnet.vod.subscription"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: filmnet-vod/filmnet.vod.subscription
backend_vault_slug: filmnet-vod-filmnet-vod-subscription
backend_local_path: /Users/benji/Desktop/Develop/backend/filmnet-vod/filmnet.vod.subscription
---

# Backend scan: filmnet-vod/filmnet.vod.subscription

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/filmnet.vod.subscription`
- Local path: `/Users/benji/Desktop/Develop/backend/filmnet-vod/filmnet.vod.subscription`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `a72120b75e3f`
- Files scanned (cap): 193

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `filmnet-vod/filmnet.vod.subscription` |
| Local clone | `/Users/benji/Desktop/Develop/backend/filmnet-vod/filmnet.vod.subscription` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/filmnet-vod/filmnet.vod.subscription` |
| Branch | `develop` |
| Commit | `a72120b75e3f` |
| Vault scan | `References/Business/Codebase/filmnet-vod-filmnet-vod-subscription.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-filmnet-vod-subscription.md` |
| Deep analyze | `./run.sh backend-analyze filmnet-vod/filmnet.vod.subscription` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-filmnet-vod-subscription.md`

### Cross-repo codebases
- `filmnet-vod/payment` → `References/Business/Codebase/filmnet-vod-payment.md`
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/edge-manager` → `References/Business/Codebase/neptune-edge-manager.md`
- `neptune/notification-management` → `References/Business/Codebase/neptune-notification-management.md`
- `neptune/precache-manager` → `References/Business/Codebase/neptune-precache-manager.md`
- `neptune/subscriptions` → `References/Business/Codebase/neptune-subscriptions.md`
- `neptune/user-activity` → `References/Business/Codebase/neptune-user-activity.md`
- `neptune/vast` → `References/Business/Codebase/neptune-vast.md`

### Auto-learn (Clio)

When chat/graph answers are thin, Clio:
1. Resolves **Repo ID** / **Local clone** from this section
2. Reads controllers, gRPC, and `.proto` from the clone
3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note

## Technology

- C#: 166 files
- JSON: 10 files
- YAML: 1 files
- Markdown: 1 files

## Solution / projects

- `Filmnet.Vod.Subscription.sln`

### Projects
- `src/Contract/Contract.csproj`
- `src/Application/Application.csproj`
- `src/Infrastructure/Filmnet.Vod.Subscription.Infrastructure/Infrastructure.csproj`
- `src/Domain/Filmnet.Vod.Subscription.Domain/Domain.csproj`
- `src/Presentation/Api/Api.csproj`

## Entrypoints

- `src/Presentation/Api/Program.cs`

## HTTP routes (sample)

- `api/v1/Account`
- `api/v1/Account/Register`
- `api/v1/subscription`
- `api/v1/subscription/packages`
- `api/v2/Account`
- `api/v2/campaign`
- `api/v2/cinema-ticket`
- `api/v2/subscription`
- `api/v2/subscription/packages`
- `exception/{versionString}`
- `info/{versionString}`
- `tickets`
- `v1/__about`
- `version`
- `{campaignId}/{msisdn}/cinema-online`
- `{campaignId}/{msisdn}/cinema-online-content/{contentId}`
- `{campaignId}/{msisdn}/subscription`
- `{campaignId}/{msisdn}/subscription-plan/{planId}`
- `{msisdn}`
- `{msisdn}/{packageId}`
- `{refreshToken}`

## Infrastructure signals

- sqlserver: 12 mention(s)
- consul: 4 mention(s)
- redis: 3 mention(s)
- sentry: 3 mention(s)

## Docker

- `src/Presentation/Api/ci/Dockerfile`

## Cross-repo references

- `filmnet-vod/payment`
- `neptune/cdn-manager`
- `neptune/edge-manager`
- `neptune/notification-management`
- `neptune/precache-manager`
- `neptune/subscriptions`
- `neptune/user-activity`
- `neptune/vast`
## Deprecated / legacy signals

_No `[Obsolete]`, legacy paths, or explicit deprecation markers found in tier-1 scan._


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
