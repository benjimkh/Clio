---
tags:
  - filmnet
  - backend
  - architecture
categories:
  - teams
  - backend
  - architecture
aliases:
  - "Backend glossary"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Glossary.md
source_sha: 18e224df99bc568843e09aa62cbee6db2550164f34c87978e592fda6121bd830
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Backend glossary

Terms for consult, feature bake, and vault search. Link to [[Product-Model-Backend]] first.

| Term | Meaning |
| --- | --- |
| **SVOD** | Subscription video on demand — monthly packages on Filmnet. |
| **AVOD** | Ad-supported streaming; VAST integration via neptune/vast. |
| **Entitlement** | Active subscription or rental unlocking playback — neptune/subscriptions + payment. |
| **Scrat** | Core catalog & public API monolith (`scrat/scrat`). |
| **Neptune** | Service group for CDN, subscriptions, notifications, edge. |
| **VAST** | Video ad serving template — neptune/vast. |
| **Continue watching** | Resume position — filmnet-vod/watchstat. |
| **Camila** | filmnet.ir web client — not in backend repo set. |
| **Indra** | Legacy Android/TV — see [[Mobile/Legacy/README]]; backend `scrat/indra`. |
| **KMP** | Filmnet-KMP rewrite — consumes same scrat APIs as Camila. |
