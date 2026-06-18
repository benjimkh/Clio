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
  - "Backend scan: filmnet-vod/filmnet-bot"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: filmnet-vod/filmnet-bot
backend_vault_slug: filmnet-vod-filmnet-bot
backend_local_path: /Users/benji/Desktop/Develop/backend/filmnet-vod/filmnet-bot
---

# Backend scan: filmnet-vod/filmnet-bot

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/filmnet-bot`
- Local path: `/Users/benji/Desktop/Develop/backend/filmnet-vod/filmnet-bot`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `8594755d73a4`
- Files scanned (cap): 18

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `filmnet-vod/filmnet-bot` |
| Local clone | `/Users/benji/Desktop/Develop/backend/filmnet-vod/filmnet-bot` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/filmnet-vod/filmnet-bot` |
| Branch | `develop` |
| Commit | `8594755d73a4` |
| Vault scan | `References/Business/Codebase/filmnet-vod-filmnet-bot.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-filmnet-bot.md` |
| Deep analyze | `./run.sh backend-analyze filmnet-vod/filmnet-bot` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-filmnet-bot.md`

### Cross-repo codebases
- `scrat/recommendation-system` → `References/Business/Codebase/scrat-recommendation-system.md`
- `scrat/scrat` → `References/Business/Codebase/scrat-scrat.md`

### Auto-learn (Clio)

When chat/graph answers are thin, Clio:
1. Resolves **Repo ID** / **Local clone** from this section
2. Reads controllers, gRPC, and `.proto` from the clone
3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note

## Technology

- C#: 8 files
- JSON: 4 files
- YAML: 1 files

## Solution / projects


### Projects
- `filmnet-bot.csproj`

## Entrypoints

- `Program.cs`

## HTTP routes (sample)

- `__about`
- `exception/{versionString}`
- `info/{versionString}`
- `version`

## Database contexts

- `BotDbContext`

## Infrastructure signals

- consul: 4 mention(s)

## Docker

- `ci/Dockerfile`

## Cross-repo references

- `scrat/recommendation-system`
- `scrat/scrat`
## Deprecated / legacy signals

_No `[Obsolete]`, legacy paths, or explicit deprecation markers found in tier-1 scan._


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
