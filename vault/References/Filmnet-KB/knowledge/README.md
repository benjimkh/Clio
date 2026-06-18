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
source_path: knowledge/README.md
source_sha: 481e29f8114ee5f6d322d6f9971ad748e13a27b9fbbf2658a49735ac2a8ad036
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Knowledge Base

This folder is the source of truth for FilmNet company, system, and workflow
knowledge.

## Rules

- Store durable facts here.
- Mark unknowns explicitly.
- Do not hide assumptions inside future prompts or runtime configuration.
- Prefer small, focused markdown files over huge monolithic context.
- Update open questions as the engineering team fills gaps.

## Current Areas

- `company/`: teams, ownership, approval rules
- `systems/`: architecture, service map, services, admin panels, delivery systems
- `workflows/`: business and engineering workflows
- `questions/`: unresolved knowledge gaps
- `source-code-discovery/`: source-backed repository scans used to update the
  higher-level knowledge base files

## Source-Backed Updates

When source-code discovery fills a gap, update the relevant higher-level file
and keep the detailed evidence in `source-code-discovery/`. Do not copy secrets
or production credential values from source repositories into the knowledge
base.

For backend/service repositories, source scans should prefer `prod` when that
branch exists, then `develop` when `prod` is absent. If neither exists, record
the scanned branch explicitly.
