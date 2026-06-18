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
  - "approval-rules"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/company/approval-rules.md
source_sha: f15a86e559730fada7a0652b8ae12b5e65b98bd4ce4be5ee6c17ff33c97a99ab
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Approval Rules

## Default Rule

Human approval is required before merge or deploy.

## Approval Matrix

| Change Type | Required Approval |
|---|---|
| Small backend-only change | Backend lead |
| Cross-team feature | Farzan Dalaee |
| Product behavior change | Farzan Dalaee |
| Playback authorization change | Farzan Dalaee + Backend lead |
| Subscription/payment/discount/voucher change | Marketing team + Kamran Abdi + Backend lead + QA |
| Cinema online ticket/payment change | Marketing team + Kamran Abdi + Backend lead + QA |
| VAST/ad-serving campaign change | Content team + Backend lead + QA |
| Recommendation algorithm/output change | Farzan Dalaee + Backend/Data owner + QA |
| Watch history/resume/continue-watch change | Farzan Dalaee + Backend lead + QA |
| Third-party data export/API change | Farzan Dalaee + Backend lead + Security/DevOps if external access changes |
| InTrack/customer analytics sync change | Backend team + Marketing team + QA |
| Database-sensitive change | Service owner + Backend lead + DBA; Farzan if risky |
| CDN/delivery/routing change | Farzan + DevOps + Mohammad CDN if CDN Manager/transcoder is affected + Infrastructure if datacenter/storage is affected |
| CDN edge monitoring/routing metrics change | Farzan + Mohammad CDN + Backend lead + DevOps + Infrastructure |
| Content publishing/transcode workflow change | Farzan + Mohammad CDN + Backend lead + Frontend lead + QA; DevOps/Infra if CDN/storage is affected |
| Manual production bulk action | Farzan + Backend lead + DBA + QA; DevOps/Infra if CDN/storage is affected |
| Infrastructure change | Farzan + Infrastructure + DevOps |
| Admin permission/RBAC change | Frontend team + Backend team; Mohammad CDN if the new admin backend is affected |
| Manual top-up, KYC, settlement redrive, or privileged admin operation | Farzan + affected service owner + Backend lead + QA; Finance/Compliance owner if applicable |
| Mobile app release/signing change | Farzan + Mobile lead + QA |
| Secret/configuration cleanup in source repos | Infra + DevOps + affected team lead |

## Release And Escalation Ownership

- Release management is handled by the CTO and team leads.
- Support escalation goes to the team lead for each affected team.
- Security cleanup/rotation for secrets found in source repos is owned by Infra
  and DevOps.
- Subscription, payment, discount, and voucher business approval comes from the
  marketing team.
- VAST campaign changes are made/approved by the content team.

## Backend Service Owner Routing

- Kamran Abdi is the service owner for payment and subscription changes.
- Mohammad Allah Verdi ("Mohammad CDN") is the service owner for CDN Manager,
  transcoder-related changes, and the new admin panel backend.
- Masih Akbari is the default backend owner/lead for backend services not
  explicitly assigned above.
