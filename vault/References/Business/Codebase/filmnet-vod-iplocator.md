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
  - "Backend scan: filmnet-vod/iplocator"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: filmnet-vod/iplocator
backend_vault_slug: filmnet-vod-iplocator
backend_local_path: /Users/benji/Desktop/Develop/backend/filmnet-vod/iplocator
---

# Backend scan: filmnet-vod/iplocator

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/iplocator`
- Local path: `/Users/benji/Desktop/Develop/backend/filmnet-vod/iplocator`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `b2d64492cc1f`
- Files scanned (cap): 35

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `filmnet-vod/iplocator` |
| Local clone | `/Users/benji/Desktop/Develop/backend/filmnet-vod/iplocator` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/filmnet-vod/iplocator` |
| Branch | `develop` |
| Commit | `b2d64492cc1f` |
| Vault scan | `References/Business/Codebase/filmnet-vod-iplocator.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-iplocator.md` |
| Deep analyze | `./run.sh backend-analyze filmnet-vod/iplocator` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-iplocator.md`

### Cross-repo codebases
- `filmnet-vod/watchstat` → `References/Business/Codebase/filmnet-vod-watchstat.md`
- `scrat/recommendation-system` → `References/Business/Codebase/scrat-recommendation-system.md`
- `scrat/scrat` → `References/Business/Codebase/scrat-scrat.md`

### Auto-learn (Clio)

When chat/graph answers are thin, Clio:
1. Resolves **Repo ID** / **Local clone** from this section
2. Reads controllers, gRPC, and `.proto` from the clone
3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note

## Technology

- C#: 17 files
- JSON: 6 files
- YAML: 1 files
- Protobuf: 1 files

## Solution / projects

- `Filmnet.Vod.IpLocator.sln`

### Projects
- `Filmnet.VOD.IpLocator.Updator/Filmnet.VOD.IpLocator.Updator.csproj`
- `Filmnet.VOD.IpLocator.Api/Filmnet.VOD.IpLocator.Api.csproj`

## Entrypoints

- `Filmnet.VOD.IpLocator.Updator/Program.cs`
- `Filmnet.VOD.IpLocator.Api/Program.cs`

## gRPC / Protobuf

- `Filmnet.VOD.IpLocator.Api/Protos/IpLocatorGrpc.proto`

Methods:
- `GetDescriptor`
- `IsIranian`

## HTTP routes (sample)

- `HASH-PASSWORD/{password}`
- `Range`
- `[controller]`
- `__about`
- `exception/{versionString}`
- `info/{versionString}`
- `version`

## Infrastructure signals

- consul: 4 mention(s)
- sentry: 3 mention(s)

## Docker

- `Filmnet.VOD.IpLocator.Api/ci/Dockerfile`

## Cross-repo references

- `filmnet-vod/watchstat`
- `scrat/recommendation-system`
- `scrat/scrat`
## Deprecated / legacy signals

_No `[Obsolete]`, legacy paths, or explicit deprecation markers found in tier-1 scan._


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
