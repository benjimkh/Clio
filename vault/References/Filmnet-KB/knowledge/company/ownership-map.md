---
tags:
  - filmnet
  - general
  - filmnet-kb
categories:
  - teams
  - general
  - filmnet-kb
aliases:
  - "ownership-map"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/company/ownership-map.md
source_sha: 395531e2c3247b13cd8c975b6138f005e3556464848fd1ed3e2978a1239b8370
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Ownership Map

## Executive Owner

| Area | Owner |
|---|---|
| Product ownership | Farzan Dalaee |
| Engineering leadership | Farzan Dalaee |
| Architecture governance | Farzan Dalaee |

## Team Ownership

| Area | Primary Owner | Notes |
|---|---|---|
| Backend APIs | Backend Team | Lead: Masih Akbari |
| Business logic | Backend Team | Includes auth, entitlement, integrations |
| Backend services without named owner | Masih Akbari | Default backend owner/lead for services not explicitly assigned to Kamran or Mohammad CDN |
| Payment and subscription domains | Kamran Abdi | Includes payment and subscription service ownership |
| CDN Manager, transcoder, new admin backend | Mohammad Allah Verdi ("Mohammad CDN") | Owns CDN Manager, transcoder-related backend work, and backend for the new admin panel |
| Web frontend | Frontend Team | Lead: Saman Maghsodian |
| Camila website | Frontend Team | Full website at https://filmnet.ir |
| Carla TV website | Frontend Team | Simple TV-oriented web experience |
| Admin frontend | Frontend Team | New admin panel is intended to replace Anil and Anouk as a single admin surface |
| Anouk admin frontend | Frontend Team | Newer React/TypeScript/Vite admin panel; target state is replacement by the new admin panel |
| Anil admin frontend | Frontend Team | Older React/TypeScript admin panel over Scrat internal APIs; target state is replacement by the new admin panel |
| Mobile apps | Mobile Team | Lead: Hossein Tahmasebi |
| Android mobile/tablet app | Mobile Team | Supports offline viewing, notifications, in-app update |
| Android TV app | Mobile Team | Installed on TV and Android box devices |
| iOS app | Mobile Team | Legacy codebase plus near-finished KMP rewrite in `github/benjimkh/Filmnet-KMP` |
| Manual QA | QA | Amir Sarshad |
| CI/CD and deployment operations | DevOps | Mohammad Ziaee, Erfan Mazraei |
| CDN operations | DevOps | DevOps owns CDN routing, edge/origin/server-group changes |
| Storage, datacenter, network | Infrastructure | Lead: Shahrokh Nemati |
| SQL Server administration | DBA | Amin Sobati |
| Backoffice gateway / ACL | Backend Team | `neptune/backofficeapigateway`; source of truth for Anouk permissions |
| Subscription/payment/cinema online backend | Kamran Abdi + Backend Team | `neptune/subscriptions`; Saman gateway lives here, other gateways live in `filmnet-vod/payment` |
| CDN Manager backend | Mohammad Allah Verdi ("Mohammad CDN") + DevOps | `neptune/cdn-manager`; DevOps owns edge/origin/server-group operational changes |
| Edge Manager / CDN routing | DevOps + Backend Team | `neptune/cdn-monitoring-manager`; backend owns monitoring worker integration |
| Precache operations | DevOps + Backend Team | `neptune/precache-manager` is active; precache-agent deployment details still need validation |
| VAST / advertising backend | Backend Team + Content Team | `neptune/vast`; content team changes campaigns |
| User activity/comments backend | Backend Team | `neptune/user-activity`; backend owns moderation policy and stored procedures |
| Notification/SMS backend | Backend Team | `neptune/notification-management`; Kavenegar and Asiatech active |
| Recommendation similarity job | Backend Team | `scrat/recommendation-system`; active daily job, quality/feature-weight policy still needs validation |
| Payment platform | Kamran Abdi + Backend Team | `filmnet-vod/payment`; active providers and finance approval path need validation |
| Subscription facade / third-party subscription API | Kamran Abdi + Backend Team | `filmnet-vod/filmnet.vod.subscription`; active consumer list needs validation |
| IP locator / ISP range management | Backend Team + DBA | `filmnet-vod/iplocator`; IP locator panel is under development |
| WatchStat / continue watching | Backend Team + DBA | `filmnet-vod/watchstat`; `FilmnetMessageWorkerService` playback worker writes consumed data |
| Third-party data export | Backend Team | `filmnet-vod/thirdpartydataservice`; consumed by web sitemap and Rubika |
| CDN edge monitoring dashboard | Backend Team + DevOps/Infrastructure | `filmnet-vod/edge-monitoring`; active in Asiatech and TCI |
| InTrack sync | Backend Team + Marketing Team | Backend sends data; marketing uses it |
| Manual bulk operations tooling | Backend Team + DBA | `filmnet-vod/bulkactions`; production run approval must be explicit |
| V2 / new admin panel | Frontend Team + Mohammad Allah Verdi ("Mohammad CDN") | `filmnet-v2/filmnet-admin-panel`; fresh unified panel under development |
| Release management | CTO + Team Leads | Current release ownership |
| Support escalation | Team Leads | Escalation goes to each affected team lead |
| Secret cleanup/rotation | Infra + DevOps | For secrets already found in source repositories |

## Unknown Ownership

- admin RBAC source-of-truth
- playback analytics ownership
- BI/data pipeline ownership
- recommendation quality ownership
- Android market release/signing ownership by store
- privileged admin operation approval owner for manual top-up, KYC, and
  settlement redrive
