---
tags:
  - filmnet
  - mobile
  - development
  - intake
categories:
  - teams
  - mobile
  - development
aliases:
  - "Mobile intake routing"
  - "Intake Mobile team"
created: 2026-06-18
cssclasses:
  - team-mobile
  - clio-native
team: Mobile
topic: development
source_repo: clio
source_path: mobile-vault-docs/development/INTAKE-ROUTING.md
source_sha: intake-routing-v1
synced_at: 2026-06-18T14:00:00+00:00
upstream_status: active
clio_mirror: false
---

# Mobile team — intake routing

When intake detects assignee **benji** / Benyamin / بنیامین (or other Mobile-map handles), prefer these vault facts for Jira drafts.

## Default ownership

| Area | Owner | Notes |
| --- | --- | --- |
| Filmnet-KMP (Android + iOS) | Mobile | Primary new-work surface |
| Legacy Indra | Mobile (Legacy lane) | Maintenance until KMP ships |
| Partner SSO on **apps** | Mobile + Backend | Web SSO often Frontend (Camila) |
| ExoPlayer, offline, notifications | Mobile | [[player/README]] |
| Deeplinks, push | Mobile | [[../deeplinking/README]] |
| Jira title/label rules | Mobile | [[JIRA]] |

## Jira defaults (FS project)

- Issue type: **Task** (not Story)
- Summary pattern: `[KMP]` / `[Android]` / `[iOS]` + readable title — see [[JIRA#Unified titles & labels]]
- Labels: `team-mobile`, platform tags from JIRA.md

## SSO / partner tasks on Mobile

1. Confirm **web vs app** — Camila SSO is **Frontend**; KMP/Indra OEM is **Mobile**
2. Read [[../../References/Business/Partner-SSO-Integrations]]
3. Backend entitlement: `filmnet-vod/payment`, `neptune/subscriptions`
4. Known web SSO bug (new tab): documented in [[FILMNET_WEB_REWRITE_PLAN]] — cite if Camila-related

## Vault paths intake should surface

- [[JIRA]] — issue types, labels, FS project
- [[AGENTS_TEAM]] · [[BEST_PRACTICES_GAPS]]
- [[../root/README]] — Mobile hub
- [[../../References/Business/Intake-Knowledge-Index]]

## When to escalate team in draft

| Signal | Suggest team in Jira |
| --- | --- |
| `scrat/camila`, Next.js, filmnet.ir | Frontend (`team-frontend`) |
| Payment cron, gRPC, subscription DB | Backend (`team-backend`) |
| KMP, Gradle, iOS, ExoPlayer | Mobile (`team-mobile`) |
