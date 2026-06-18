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
  - "Backend scan: filmnet-vod/filmnetvodtools"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: filmnet-vod/filmnetvodtools
backend_vault_slug: filmnet-vod-filmnetvodtools
backend_local_path: /Users/benji/Desktop/Develop/backend/filmnet-vod/filmnetvodtools
---

# Backend scan: filmnet-vod/filmnetvodtools

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/filmnetvodtools`
- Local path: `/Users/benji/Desktop/Develop/backend/filmnet-vod/filmnetvodtools`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `59fa927e3cf1`
- Files scanned (cap): 809

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `filmnet-vod/filmnetvodtools` |
| Local clone | `/Users/benji/Desktop/Develop/backend/filmnet-vod/filmnetvodtools` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/filmnet-vod/filmnetvodtools` |
| Branch | `develop` |
| Commit | `59fa927e3cf1` |
| Vault scan | `References/Business/Codebase/filmnet-vod-filmnetvodtools.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-filmnetvodtools.md` |
| Deep analyze | `./run.sh backend-analyze filmnet-vod/filmnetvodtools` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-filmnetvodtools.md`

### Cross-repo codebases
- `filmnet-vod/watchstat` → `References/Business/Codebase/filmnet-vod-watchstat.md`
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

- C#: 492 files
- JavaScript: 120 files
- JSON: 25 files
- Markdown: 2 files
- Protobuf: 2 files
- YAML: 1 files
- TypeScript: 1 files

## Solution / projects

- `FilmnetCDN.sln`
- `Filmnet.VOD.FileManager/FilmnetCDN.sln`

### Projects
- `FilmnetVisitMessage/FilmnetVisitMessage.csproj`
- `VoucherCodeGenerator/VoucherCodeGenerator.csproj`
- `MigrateWatchDataToRedis/MigrateWatchDataToRedis.csproj`
- `Filmnet.DB.Neptune_WatchStats/Filmnet.DB.Neptune_WatchStats.csproj`
- `Filmnet.VOD.FileManager/Filmnet.VOD.FileManager.csproj`
- `SimpleDashboard/SimpleDashboard.csproj`
- `Filmnet.VOD.CodeCheck.Api/Filmnet.VOD.CodeCheck.Api.csproj`
- `FeedSearchya/FeedSearchya.csproj`
- `Filmnet.DB.Neptune_Notification/Filmnet.DB.Neptune_Notification.csproj`
- `DB_Neptune_Vast/DB_Neptune_Vast.csproj`
- `ClickHouseSuppoort/ClickHouseSuppoort.csproj`
- `CopyOrigin/CopyOrigin.csproj`
- `IntervalTree/IntervalTree.csproj`
- `GolrangReport/GolrangReport.csproj`
- `HelperLib/HelperLib.csproj`
- `CodeCheckerTest/CodeCheckerTest.csproj`
- `CasandraClient/CasandraClient.csproj`
- `FilmnetMessageHandler/FilmnetMessageHandler.csproj`
- `FilmnetCDN/FilmnetCDN.csproj`
- `Db_Neptune_CdnManager/Db_Neptune_CdnManager.csproj`
- `DiscountCodeGenerator/DiscountCodeGenerator.csproj`
- `RabbitSubscriber/RabbitSubscriber.csproj`
- `Filmnet.DB.Neptune_Subscription/Filmnet.DB.Neptune_Subscription.csproj`
- `CleanOrigin/CleanOrigin.csproj`
- `FilmnetProjectConversion/FilmnetProjectConversion.csproj`
- `IntervalTreeTest/IntervalTreeTest.csproj`
- `FilimoTest/FilimoTest.csproj`
- `Filmnet.VOD.Filemanager.Api/Filmnet.VOD.Filemanager.Api.csproj`
- `AC.TVN.SAAPA.REPOERTVIEWER/AC.TVN.SAAPA.REPOERTVIEWER.csproj`
- `ClickHouseToWatchStat/ClickHouseToWatchStat.csproj`
- `UserWatchProfileMigration/UserWatchProfileMigration.csproj`
- `FilmnetMessageWorkerService/FilmnetMessageWorkerService.csproj`
- `Filmnet.VOD.DiscountManager/Filmnet.VOD.DiscountManager.csproj`
- `Filmnet.DB.FilmnetElastic/Filmnet.DB.FilmnetElastic.csproj`

## Entrypoints

- `FilmnetVisitMessage/Program.cs`
- `VoucherCodeGenerator/Program.cs`
- `MigrateWatchDataToRedis/Program.cs`
- `Filmnet.VOD.FileManager/Program.cs`
- `SimpleDashboard/Program.cs`
- `Filmnet.VOD.CodeCheck.Api/Program.cs`
- `FeedSearchya/Program.cs`
- `ClickHouseSuppoort/Program.cs`
- `CopyOrigin/Program.cs`
- `GolrangReport/Program.cs`
- `CodeCheckerTest/Program.cs`
- `CasandraClient/Program.cs`
- `FilmnetCDN/Program.cs`
- `DiscountCodeGenerator/Program.cs`
- `CleanOrigin/Program.cs`
- `FilmnetProjectConversion/Program.cs`
- `IntervalTreeTest/Program.cs`
- `FilimoTest/Program.cs`
- `Filmnet.VOD.Filemanager.Api/Program.cs`
- `ClickHouseToWatchStat/Program.cs`

## gRPC / Protobuf

- `Filmnet.VOD.CodeCheck.Api/Protos/codecheck.proto`
- `CodeCheckerTest/CdnManager.proto`

Methods:
- `Get`
- `GetCodeData`
- `GetFreeAccessUrl`
- `GetFreeMp4Urls`
- `GetList`
- `GetMp4Urls`
- `GetSubscription`
- `GetUrl`

## HTTP routes (sample)

- `[controller]`

## Infrastructure signals

- rabbitmq: 59 mention(s)
- redis: 19 mention(s)
- elasticsearch: 6 mention(s)
- sentry: 2 mention(s)

## Docker

- `FilmnetMessageWorkerService/ci/Dockerfile`

## Cross-repo references

- `filmnet-vod/watchstat`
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
| deprecation_comment | // To enable legacy code generation, change the value of the 'Code Generation St | `AC.TVN.SAAPA.REPOERTVIEWER/SaapaDB.Designer.cs`:2 | — |
| deprecation_comment | // property to 'Legacy ObjectContext'. This property is available in the Propert | `AC.TVN.SAAPA.REPOERTVIEWER/SaapaDB.Designer.cs`:3 | — |


## README excerpt

<!-- IGNORE THE HTML BLOCK BELOW, THE INTERESTING PART IS AFTER IT -->

<h1 align="center">Popper.js</h1>

<p align="center">
    <strong>A library used to position poppers in web applications.</strong>
</p>

<p align="center">
    <img src="http://badge-size.now.sh/https://unpkg.com/popper.js/dist/popper.min.js?compression=brotli" alt="Stable Release Size"/>
  <img src="http://badge-size.now.sh/https://unpkg.com/popper.js/dist/popper.min.js?compression=gzip" alt="Stable Release Size"/>
    <a href="https://codeclimate.com/github/FezVrasta/popper.js/coverage"><img src="https://codeclimate.com/github/FezVrasta/popper.js/badges/coverage.svg" alt="Istanbul Code Coverage"/></a>
    <a href="https://www.npmjs.com/browse/depended/popper.js"><img src="https://badgen.net/npm/dependents/popper.js" alt="Dependents packages" /></a>
    <a href="https://spectrum.chat/popper-js" target="_blank"><img src="https://img.shields.io/badge/chat-on_spectrum-6833F9.svg?logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyBpZD0iTGl2ZWxsb18xIiBkYXRhLW5hbWU9IkxpdmVsbG8gMSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIiB2aWV3Qm94PSIwIDAgMTAgOCI%2BPGRlZnM%2BPHN0eWxlPi5jbHMtMXtmaWxsOiNmZmY7fTwvc3R5bGU%2BPC9kZWZzPjx0aXRsZT5zcGVjdHJ1bTwvdGl0bGU%2BPHBhdGggY2xhc3M9ImNscy0xIiBkPSJNNSwwQy40MiwwLDAsLjYzLDAsMy4zNGMwLDEuODQuMTksMi43MiwxLjc0LDMuMWgwVjcuNThhLjQ0LjQ0LDAsMCwwLC42OC4zNUw0LjM1LDYuNjlINWM0LjU4LDAsNS0uNjMsNS0zLjM1UzkuNTgsMCw1LDBaTTIuODMsNC4xOGEuNjMuNjMsMCwxLDEsLjY1LS42M0EuNjQuNjQsMCwwLDEsMi44Myw0LjE4Wk01LDQuMThhLjYzLjYzLDAsMSwxLC42NS0uNjNBLjY0LjY0LDAsMCwxLDUsNC4xOFptMi4xNywwYS42My42MywwLDEsMSwuNjUtLjYzQS42NC42NCwwLDAsMSw3LjE3LDQuMThaIi8%2BPC9zdmc%2B" alt="Get support or discuss"/></a>
    <br />
    <a href="https://travis-ci.org/FezVrasta/popper.js/branches" target="_blank"><img src="https://travis-ci.org/FezVrasta/popper.js.svg?branch=master" alt="Build Status"/></a>
    <a href="https://saucelabs.com/u/popperjs" target="_blank"><img src="https://badges.herokuapp.com/browsers?labels=none&googlechr


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
