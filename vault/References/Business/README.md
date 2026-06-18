---
tags:
  - filmnet
  - business
  - business
  - map
categories:
  - references
  - business
aliases:
  - "Business intelligence"
created: 2026-06-18
cssclasses:
  - clio-native
  - business-intel
topic: business
source_repo: clio
synced_at: 2026-06-18T10:17:30+00:00
clio_mirror: false
---

# Business intelligence

Clio-generated business corpus for consult, competitor analysis, and feature baking.

## Index

- [[Intake-Knowledge-Index]] — task intake retrieval map (teams, SSO, partners)
- [[Partner-SSO-Integrations]]
- [[Partner-Products-Index]]
- [[Filmnet-System-Map]]
- [[Filmnet-Business-Overview]]
- [[Deprecated-Services-Map]]
- [[Competitor-Gap-Analysis]]
- [[Competitor-Recommendations]]
- [[Learnings/Competitor-Intel-Index]] — structured competitor facts (local-model path)
- [[Learnings/Filmnet-Site-Intel-Index]] — filmnet.ir UX/business crawl (Consult baseline)
- [[Filmnet-System-Map]] — links all 17 repo scans
- Codebase scans (17 repos): `References/Business/Codebase/` — `./run.sh backend-scan`
- Competitor clippings: `References/Business/Competitors/`
- Feature PRDs: `References/Business/Features/`

## Model tiers

| Tier | When | Command / flag |
| --- | --- | --- |
| 0 — deterministic | Always | `./run.sh backend-scan` · `./run.sh business-map --no-llm` |
| 1 — local LLM | Optional polish | `./run.sh business-map` (set `CLIO_BUSINESS_MAP_LLM=true`) |
| 2 — Claude | One-time vault rebuild | `./run.sh competitor-scan` · `./run.sh filmnet-site-scan` · feature bake flags |

After tier-2 runs, consult/Ops use **Learnings/** + JSON caches — no Claude required per request.

## Commands

- `./run.sh backend-clone` — clone/pull 17 repos
- `./run.sh backend-scan` — tier-1 codebase scan
- `./run.sh business-map` — regenerate map docs (scans only by default)
- `./run.sh competitor-scan` — fetch + Claude vault rebuild + intel cache
- `./run.sh filmnet-site-scan` — crawl filmnet.ir once → UX/business baseline
- `./run.sh feature-bake "idea"` or chat `feature: ...`
