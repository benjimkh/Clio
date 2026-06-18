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
  - "README"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: product-KB/README.md
source_sha: 2c42475f344c753d77daa4c19345b52a021eda206796698be553d74d16caa157
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Product Knowledge Base

## Purpose

This directory is a product-manager / product-owner knowledge base derived from
the engineering knowledge base. It is designed as reference material for a
Product Agent that must understand FilmNet's product surfaces, ownership,
operational constraints, approval gates, and unresolved discovery questions
before writing implementation-ready specs.

The Product Agent should use this directory as product context. It should use
the engineering `knowledge/` directory for deeper source-code or service-level
details.

## Product Agent Operating Rules

- Never code.
- Do not assume undocumented architecture.
- Convert business needs into implementation-ready specs for engineering.
- Ask clarifying questions when product behavior, owner, rollout, or risk is
  unclear.
- Always identify affected clients, backend domains, admin panels, data flows,
  owners, approval gates, QA impact, release impact, and rollback needs.
- Treat all production-impacting changes as requiring human approval before
  merge or deploy.
- Do not copy secrets, tokens, credentials, or private config values into specs.

## Recommended Reading Order

1. `company-product-context.md`
2. `product-surfaces.md`
3. `domains/product-domain-map.md`
4. `ownership-and-approval.md`
5. `workflows/content-publishing.md`
6. `agent-guidance/product-agent-playbook.md`
7. `agent-guidance/spec-template.md`
8. `questions/top-product-questions.md`
9. `questions/product-open-questions.md`

## Source Of Truth Relationship

- This Product KB is a product-oriented summary.
- Engineering source of truth remains under `knowledge/`.
- If this Product KB conflicts with `knowledge/`, verify the latest state in
  `knowledge/` and update this directory.

## Last Updated

2026-05-16
