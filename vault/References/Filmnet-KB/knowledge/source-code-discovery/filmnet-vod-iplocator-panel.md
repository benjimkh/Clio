---
tags:
  - filmnet
  - tech
  - filmnet-kb
categories:
  - teams
  - tech
  - filmnet-kb
aliases:
  - "filmnet-vod-iplocator-panel"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-iplocator-panel.md
source_sha: caff4ac8ef42ee40135b7512d488648fbf52d72e99ba9a3f5ab90a384dbecf32
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/iplocator-panel

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/iplocator-panel`
- Local path: `source-repos/filmnet-vod/iplocator-panel`
- Scan status: repository cloned; no implementation source found on `main`
- Scan date: 2026-05-15

## High-Level Classification

`iplocator-panel` appears to be an intended panel/admin UI repository for the
FilmNet IP locator domain, but the cloned `main` branch currently contains only
the default GitLab README and an initial commit.

No frontend, backend, deployment, or configuration source files were visible in
the initial source scan.

## Confirmed From Repository

- Repository exists on `git.scratnet.com`.
- Default branch observed locally: `main`.
- Latest visible commit in shallow clone: `Initial commit`.
- Visible files:
  - `README.md`

## Related Known System

The backend/service source for this domain is documented separately:

- `knowledge/source-code-discovery/filmnet-vod-iplocator.md`

That service handles IP locator and ISP range management through REST/gRPC APIs.

## Not Confirmed From Source Yet

No panel source files were available to validate:

- framework or language
- IP range management UI
- ISP management UI
- authentication and authorization model
- API integration with `filmnet-vod/iplocator`
- deployment/runtime model
- production status

## Needs Validation

- Is this repository active, abandoned, or reserved?
- Does the implementation exist on another branch or another namespace?
- Is there currently any UI for IP locator/ISP range management?
- If a UI exists, does it use this repo or a generic admin panel?
- Who owns IP locator operational workflows?
