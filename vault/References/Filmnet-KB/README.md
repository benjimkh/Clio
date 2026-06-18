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
source_path: README.md
source_sha: 09fc0ff43a7fc3e111bd7e378a0371bdcb9048f92094613f08e22e8c6bcc9d6a
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Knowledge Base

This repository is the working knowledge base for FilmNet company, product,
architecture, systems, and operational workflows.

The current goal is simple: collect reliable company knowledge first. Runtime
configuration and automation should be added later only after the knowledge base
is mature enough to be useful.

## Knowledge Base Rules

- Store durable FilmNet facts in markdown files.
- Keep assumptions separate from confirmed facts.
- Missing FilmNet knowledge must be captured as structured questions, not guessed.
- Prefer simple, human-readable documents over runtime-specific configuration.
- Avoid adding runtime-specific folders until the company knowledge base is more complete.

## Repository Layout

```text
knowledge/
  company/                Organization, ownership, approval, team constraints
  systems/                Architecture, services, admin panels, delivery systems
  workflows/              Business and operational workflows
  questions/              Open questions to complete with FilmNet teams
```

The root files (`architecture.md`, `teams-organization.md`,
`architecture-draft.yml`, and `services.md`) remain human-friendly entry points
while the `knowledge/` folder becomes the long-term organized source of truth.

## Current Knowledge Status

Known:

- FilmNet is an OTT / VOD streaming platform.
- Product ownership is currently handled by Farzan Dalaee as CTO/CPO.
- Backend, frontend, mobile, QA, DevOps, infrastructure, and DBA ownership are
  partially documented.
- Delivery architecture includes nginx edge, Apache Traffic Server shield,
  nginx origins, nginx-vod/kaltura, HLS/MP4 delivery, JWT playback authorization,
  video.js, storage, and datacenter infrastructure.
- Admin workflows currently involve Anouk and Anil panels.
- Client products include Camila website, Carla TV website, Android app,
  Android TV app, and iOS app.
- Known active source repositories are tracked in
  `knowledge/systems/source-repositories.md`.

Unknowns are tracked in the relevant knowledge files and should be completed
incrementally with the engineering team.
