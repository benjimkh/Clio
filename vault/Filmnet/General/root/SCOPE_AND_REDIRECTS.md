---
tags:
  - filmnet
  - general
aliases:
  - "SCOPE AND REDIRECTS"
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: root
source_repo: filmnet-kmp
source_path: docs/kb/SCOPE_AND_REDIRECTS.md
source_sha: fce66bdcca8c9915bb4e358ba53abbbd93571e42e4239c0ce63fc11b3f59f859
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Scope and redirects

**In scope (Filmnet-KMP / client SWE):** Android mobile, Android TV, iOS app, shared KMP (`core/*`, `features/*`, `designSystem/*`), VAST ad player packages.

**Out of scope — redirect, do not invent answers:**

| Topic | Redirect to |
|-------|-------------|
| REST API contracts, server bugs, API latency | Backend / API team |
| CDN, media origin, billing backend | Infra / backend (not client repo) |
| Play Store / App Store / Myket / Cafe Bazaar metadata, rejections | Release / store owners |
| Production incident without client repro | On-call / incident channel (when defined) |

When unsure: ask *"Is this visible in the mobile/TV app?"* — **no** → likely **REDIRECT**.
