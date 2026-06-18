---
tags:
  - filmnet
  - business
  - frontend
  - codebase
  - scrat
categories:
  - references
  - business
aliases:
  - "Frontend scan: scrat/carla"
created: 2026-06-18
cssclasses:
  - clio-native
  - business-intel
topic: frontend
source_repo: clio
synced_at: 2026-06-18T07:39:08+00:00
clio_mirror: false
frontend_repo_id: scrat/carla
frontend_vault_slug: scrat-carla
frontend_local_path: /Users/benji/Desktop/Develop/carla
---

# Frontend scan: scrat/carla

## Repository

- URL: `https://git.scratnet.com/scrat/carla`
- Local path: `/Users/benji/Desktop/Develop/carla`
- Scan date: 2026-06-18
- Branch: `develop`
- Commit: `9b53d1c78951`
- Files scanned (cap): 446

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone.

| Field | Value |
| --- | --- |
| Repo ID | `scrat/carla` |
| Stack | frontend |
| Local clone | `/Users/benji/Desktop/Develop/carla` |
| Git URL | `https://git.scratnet.com/scrat/carla` |
| Branch | `develop` |
| Commit | `9b53d1c78951` |
| Vault scan | `References/Business/Frontend/scrat-carla.md` |
| KB discovery | `✓ References/Filmnet-KB/knowledge/source-code-discovery/scrat-carla.md` |
| Tier-1 rescan | `./run.sh frontend-scan --force` |

### Related vault

- [[Codebase-Index]]
- [[Frontend-Codebase-Index]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/scrat-carla.md`

## Technology

- Next.js ^11.1.4
- React ^17.0.2

### Languages (file counts)
- TypeScript: 340
- JavaScript: 31
- JSON: 7
- CSS: 4
- Markdown: 2

## npm scripts

- `copyLocalDev`
- `copyLocalProd`
- `copyLocalStage`
- `copyLinuxDev`
- `copyLinuxProd`
- `copyLinuxStage`
- `dev`
- `prod`
- `stage`
- `linux-dev`
- `linux-prod`
- `linux-stage`
- `lint`
- `format`
- `build`
- `start`

## Key dependencies (sample)

- `@dailymotion/vast-client`
- `@dailymotion/vmap`
- `@emotion/babel-plugin`
- `@emotion/react`
- `@emotion/styled`
- `@sentry/nextjs`
- `@types/bowser`
- `@types/fscreen`
- `@types/lscache`
- `@types/node`
- `@types/qs`
- `@types/react`
- `@types/react-dom`
- `@typescript-eslint/eslint-plugin`
- `@typescript-eslint/parser`
- `abortcontroller-polyfill`
- `axios`
- `bowser`
- `dotenv`
- `eslint`
- `eslint-config-airbnb`
- `eslint-config-prettier`
- `eslint-config-standard`
- `eslint-plugin-import`
- `eslint-plugin-jsx-a11y`
- `eslint-plugin-node`
- `eslint-plugin-promise`
- `eslint-plugin-react`
- `eslint-plugin-react-hooks`
- `fscreen`
- `intl`
- `lscache`
- `next`
- `next-transpile-modules`
- `prettier`
- `qrcode.react`
- `qs`
- `react`
- `react-dom`
- `react-gtm-module`

## Routes / pages (sample)

- `/404`
- `/500`
- `/agent/index`
- `/apps`
- `/bookmarks/index`
- `/categories/[...params]`
- `/categories/index`
- `/cinema-online/index`
- `/contents/[id]/[[...info]]`
- `/contents/index`
- `/genres/[...params]`
- `/index`
- `/live`
- `/login/index`
- `/login/mobile`
- `/play/[id]/[type]`
- `/tickets/[id]`
- `/user/continue-watching/index`
- `/user/history/index`
- `/user/index`
- `/user/packages/index`
- `/user/profile-pin/index`
- `/user/select-profile/index`
- `/version`

## Environment variables (names only)

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_API_BASE_URL_SSR`
- `NEXT_PUBLIC_GTM`
- `NEXT_PUBLIC_SENTRY_DSN`
- `NEXT_PUBLIC_VERSION`

## Docker

- `Dockerfile`

## Config

- `next.config.js`

## README excerpt

# Carla — Filmnet Web TV
A Next.js 11 web application for the Filmnet video streaming platform. It supports SSR content pages, a full-featured video player, multi-profile accounts, and a spatial-navigation system designed for TV/remote-control use.
---


## Product surface

_Tier-1 scan from `config/frontend_repos.yaml`. For deeper discovery see Filmnet-KB source-code-discovery note when mirrored._
