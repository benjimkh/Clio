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
  - "ownership-and-approval"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: product-KB/ownership-and-approval.md
source_sha: 110e26e8ad559552d1215b5264d3eb34e146b8452dca0e02c0f4c5b77bc90164
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Ownership And Approval

## Default Rule

Human approval is required before merge or deploy.

## Owner Routing

| Change Area | Primary Owner / Reviewer |
|---|---|
| Product behavior | Farzan Dalaee |
| Backend services without named owner | Masih Akbari |
| Payment/subscription | Kamran Abdi + Backend Team |
| CDN Manager/transcoder/new admin backend | Mohammad Allah Verdi ("Mohammad CDN") |
| Web frontend | Saman Maghsodian + Frontend Team |
| Mobile apps | Hossein Tahmasebi + Mobile Team |
| Manual QA | Amir Sarshad |
| DevOps/deployments | Mohammad Ziaee, Erfan Mazraei |
| Infrastructure/storage/datacenter/network | Shahrokh Nemati + Infrastructure Team |
| SQL Server/database-sensitive changes | Amin Sobati + DBA |

## Approval Matrix For Product Specs

| Change Type | Required Approval |
|---|---|
| Product behavior change | Farzan Dalaee |
| Cross-team feature | Farzan Dalaee |
| Small backend-only change | Backend lead |
| Playback authorization change | Farzan + Backend lead |
| Subscription/payment/discount/voucher change | Marketing team + Kamran Abdi + Backend lead + QA |
| Cinema online ticket/payment change | Marketing team + Kamran Abdi + Backend lead + QA |
| VAST/ad-serving campaign change | Content team + Backend lead + QA |
| Recommendation algorithm/output change | Farzan + Backend/Data owner + QA |
| Watch history/resume/continue-watch change | Farzan + Backend lead + QA |
| Third-party data export/API change | Farzan + Backend lead + Security/DevOps if external access changes |
| InTrack/customer analytics sync change | Backend team + Marketing team + QA |
| Database-sensitive change | Service owner + Backend lead + DBA; Farzan if risky |
| CDN/delivery/routing change | Farzan + DevOps + Mohammad CDN if CDN Manager/transcoder is affected + Infrastructure if datacenter/storage is affected |
| Content publishing/transcode workflow change | Farzan + Mohammad CDN + Backend lead + Frontend lead + QA; DevOps/Infra if CDN/storage is affected |
| Manual production bulk action | Farzan + Backend lead + DBA + QA; DevOps/Infra if CDN/storage is affected |
| Infrastructure change | Farzan + Infrastructure + DevOps |
| Admin permission/RBAC change | Frontend team + Backend team; Mohammad CDN if new admin backend is affected |
| Privileged admin operation | Farzan + affected service owner + Backend lead + QA; Finance/Compliance owner if applicable |
| Mobile app release/signing change | Farzan + Mobile lead + QA |
| Secret/configuration cleanup | Infra + DevOps + affected team lead |

## Product Agent Checklist

Every spec should include:

- named product owner
- affected domain owner
- affected technical systems
- required approval gate
- QA owner and test scope
- rollout/deploy owner
- rollback owner and rollback plan
- open questions that block implementation
