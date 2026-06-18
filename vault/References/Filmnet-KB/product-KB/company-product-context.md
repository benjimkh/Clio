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
  - "company-product-context"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: product-KB/company-product-context.md
source_sha: ff970972efe49b40cf448a2e92602c96d8edd11e9d2aedbffed796edb0847510
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Company And Product Context

## Company

FilmNet is an OTT / VOD streaming platform with subscription, cinema-online,
advertising, ISP/partner, and multi-device playback experiences.

## Executive Ownership

- Product ownership: Farzan Dalaee
- Engineering leadership: Farzan Dalaee
- Architecture governance: Farzan Dalaee

There is currently no dedicated Product team and no dedicated Designer. Product
ownership is handled by Farzan, with implementation and discovery supported by
engineering team leads.

## Product Operating Model

- Product decisions should be explicit and written.
- Specs should be implementation-ready before moving to engineering.
- Human approval is required before merge or deploy.
- Manual QA is the current QA model.
- Production workflows should prefer safe rollout, auditability, and rollback
  planning.
- AI agents should preserve role separation:
  - Product Agent clarifies, scopes, and writes specs.
  - Engineering Agent implements.
  - QA Agent validates.
  - Reviewer Agent reviews code, architecture, maintainability, and security.

## Teams

| Area | Team / Owner |
|---|---|
| Backend lead | Masih Akbari |
| Payment and subscription domains | Kamran Abdi |
| CDN Manager, transcoder, new admin backend | Mohammad Allah Verdi ("Mohammad CDN") |
| Frontend lead | Saman Maghsodian |
| Mobile lead | Hossein Tahmasebi |
| Manual QA | Amir Sarshad |
| DevOps | Mohammad Ziaee, Erfan Mazraei |
| Infrastructure lead | Shahrokh Nemati |
| DBA | Amin Sobati |

## Product Constraints

- Manual QA only.
- Multiple active admin panels are still in use.
- The new unified admin panel is under development.
- Content publishing is still a cross-panel workflow.
- Android and Android TV are currently active in `scrat/indra`.
- KMP is the planned replacement path for Android mobile, Android TV, and iOS.
- Checked-in credential-looking values exist in some source repositories and
  need a formal cleanup/rotation policy.

## Product Agent Principle

When the Product Agent is uncertain, it should write the uncertainty into the
spec as an open question instead of inventing the answer.
