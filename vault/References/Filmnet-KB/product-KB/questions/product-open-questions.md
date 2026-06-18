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
  - "product-open-questions"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: product-KB/questions/product-open-questions.md
source_sha: 8b2d67c72f8119ad199d736fad1b92985d6254581fb5b7afa95d4d0d6f571b89
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Product Open Questions

This file is a product-oriented backlog of unknowns. It is not a full duplicate
of `knowledge/questions/open-questions.md`; it focuses on questions a Product
Agent should care about when writing specs.

## Admin And Backoffice

- What is the final backend repo/API boundary for the fresh unified admin panel?
- Which Anil and Anouk workflows will be rebuilt first?
- What is the cutover plan from Anil/Anouk to the new unified admin panel?
- Who owns final admin UX/product decisions while there is no dedicated Product
  or Design team?
- What audit logging model is required for privileged admin operations?

## Subscription, Payment, And Monetization

- What is the exact source-of-truth split between `neptune/subscriptions`,
  `filmnet-vod/payment`, and `filmnet-vod/filmnet.vod.subscription`?
- What is the full payment provider runbook for confirmation, reconciliation,
  retry, and rollback?
- Which gift subscription, SSO subscription, campaign SMS, voucher, and discount
  paths are active?
- What is the production plan for Homa SSO?

## Playback, CDN, And Publishing

- What is the complete cache invalidation workflow beyond file path?
- What protection should exist for precache manager and agents?
- What is the incident escalation path for playback incidents not caught by edge
  monitoring?
- What is the canonical content/video-file lifecycle from upload to publish?
- Can subtitles/audio tracks be edited after transcode?
- What approval, audit, dry-run, and rollback process should exist for manual
  bulk operations?

## Client Applications

- What feature parity target should exist between Camila, Carla, Android,
  Android TV, iOS/KMP, and KMP future targets?
- What is the KMP migration plan from Indra and legacy iOS?
- Which clients support subtitles and audio-track selection today?
- Which Android package names are active in each market?
- What is the App Store/TestFlight release process for the KMP iOS rewrite?
- Are KMP `tvOSApp` and `webApp` production targets or experiments?

## Analytics And Recommendation

- What is the source-of-truth analytics event taxonomy across GA4, InTrack,
  Metrix, Firebase, backend events, and clients?
- What alerting should exist for InTrack sync failures?
- What is the recommendation refresh SLA and failure-alerting policy?
- Who owns recommendation quality and feature-weight approval?

## Security And Compliance

- What is the official policy for checked-in credential-looking values?
- Which repositories need formal secret review by Infra/DevOps?
- What production audit requirements exist for subscription, campaign, VAST,
  content publishing, and admin permission changes?
- What approval path is required for manual top-up, KYC changes, settlement
  redrive, and role changes?
