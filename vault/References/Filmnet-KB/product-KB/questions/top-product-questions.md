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
  - "top-product-questions"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: product-KB/questions/top-product-questions.md
source_sha: e5d67adc6b4e6b7eb115c31edc911012edf59fca0b66a583d22457a89da1aabb
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Top Product Questions

These are the highest-impact questions to answer first because they affect
production safety, ownership, rollout, and the quality of implementation-ready
specs.

1. What is the final backend repo/API boundary for the fresh unified admin
   panel?
2. What is the cutover plan from Anil/Anouk to the new unified admin panel?
3. What is the exact source-of-truth split between `neptune/subscriptions`,
   `filmnet-vod/payment`, and `filmnet-vod/filmnet.vod.subscription`?
4. What protection should be added in front of `neptune/precache-manager` and
   `precache-agent`?
5. What is the production deployment map for `neptune/precache-agent`,
   including which edge hosts/data centers run it?
6. What dry-run, approval, audit, and rollback process should exist for
   `filmnet-vod/bulkactions`?
7. What is the exact database ownership map by service/domain, especially
   shared MSSQL databases and direct cross-service reads?
8. What is the standard observability target beyond `/__about/version`,
   including dashboards, alerts, logs, and on-call escalation?
9. What is the KMP migration plan from `scrat/indra` Android/Android TV and
   legacy iOS to `github/benjimkh/Filmnet-KMP`?
10. What security/secret cleanup policy should apply to credential-looking
    values already found in source repositories?

## Why These Matter

- They define ownership and approval gates.
- They reduce production risk in payment, playback, publishing, and admin
  operations.
- They help the Product Agent know when a request is safe to spec and when it
  must ask more questions.
- They make future multi-agent execution safer because engineering agents will
  receive clearer boundaries.
