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
  - "neptune-precache-manager"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-precache-manager.md
source_sha: 4a1244ad370181d8c2d30b200c4dc5a4dab5b36e2931138853f7039d7b8d3e6f
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/precache-manager

## Repository

- Namespace: `neptune`
- Repository: `precache-manager`
- Local path: `source-repos/neptune/precache-manager`
- Branch inspected: `main`
- Inspection mode: read-only source scan

## Summary

`neptune/precache-manager` is a Go HTTP service that coordinates FilmNet edge
precaching. It validates requested FilmNet content IDs, resolves primary video
file IDs through SQL Server, requests signed HLS URLs from CDN Manager over
gRPC, selects target CDN edges, triggers `precache-agent` on those edges, and
tracks edge cache status callbacks.

This repository appears to be the manager/orchestrator side of the precache
system. The paired edge-side worker is likely `neptune/precache-agent`.

## Confirmed From Code

### Technology Stack

- Go.
- HTTP server using the standard library.
- SQL Server through `github.com/microsoft/go-mssqldb`.
- gRPC client for CDN Manager.
- File-backed status persistence.
- HTML dashboard templates.
- Unit tests for edge repository, precache handlers, edge status handlers, and
  file status store.

### Runtime / Deployment

- Dockerfile builds `cmd/precache-manager`.
- Runtime image is distroless static Debian non-root.
- Exposes port `8080`.
- Default listen address is `:8080`.
- Compose file exists for local development.

### Configuration

Required environment variables:

- `PRECACHE_MANAGER_DB_URI`
- `PRECACHE_MANAGER_BASE_URL`
- `PRECACHE_MANAGER_CDN_MANAGER_ADDR`

Optional/defaulted environment variables:

- `PRECACHE_MANAGER_LISTEN_ADDR`
- `PRECACHE_MANAGER_EDGE_CALL_WAIT`
- `PRECACHE_MANAGER_STATUS_STORE_PATH`

No secret values are documented here.

### HTTP Endpoints

Confirmed endpoints:

- `GET /healthz`
- `POST /precache`
- `POST /api/v1/edge/status`
- `GET /dashboard`
- `GET /dashboard/statuses`
- `POST /dashboard/reload`

### Precache Flow

`POST /precache` accepts form data:

- `contentsID`: comma-separated FilmNet content UUIDs.
- `domains`: optional comma-separated edge domains.
- `cache_type`: optional cache type, such as HLS, MP4, or both.

Confirmed behavior:

- validates content IDs
- resolves content IDs to primary `VideoFileId` from
  `[Filmnet-Scrat].dbo.VideoContentFiles`
- loads active/healthy hot parent edges from `Neptune_CdnManager.dbo.Edges`
- validates explicitly requested edge domains when provided
- calls CDN Manager gRPC `GetUrl` to get HLS/M3U8 URLs
- extracts titles from M3U8 URL paths
- returns `202 Accepted` before background edge calls complete
- triggers `precache-agent` on one hot edge per data center first
- waits a configured delay, default 2 minutes
- then contacts remaining target edges concurrently on a best-effort basis

### Edge Status Flow

`POST /api/v1/edge/status` accepts cache status callbacks with fields such as:

- `agent_id`
- `status`
- `url`
- `progress`
- `retry_count`
- `timestamp`
- optional byte counts, duration fields, and error text

Valid statuses are:

- `downloading`
- `completed`
- `failed`

Status is persisted by `(agent_id, url)` into a JSON file at
`PRECACHE_MANAGER_STATUS_STORE_PATH`.

### CDN Manager Integration

The repository vendors/copies a CDN Manager protobuf with methods such as:

- `Get`
- `GetList`
- `GetUrl`
- `GetFreeAccessUrl`
- `GetMp4Urls`
- `GetFreeMp4Urls`

The manager currently calls `GetUrl` and treats the resolved primary
`VideoFileId` as CDN Manager `UniqueId`.

### Precache Agent Integration

The manager calls each edge agent at:

- `http://<edge-domain>:8081/api/v1/cache`

It sends JSON cache requests with:

- `id`
- `url`
- `type`
- `priority`
- `max_retries`

Multiple M3U8 URLs are passed using a pipe delimiter internally because CDN URLs
can contain commas.

### Edge Data

The manager polls `Neptune_CdnManager.dbo.Edges` every 10 seconds and stores the
edge list in memory.

It filters default target edges to:

- active
- not deleted
- healthy
- parent/root edges only
- edge type `hot`

### Tests

Test files found:

- `internal/edge/memory_repository_test.go`
- `internal/handlers/edge_status_test.go`
- `internal/handlers/precache_test.go`
- `internal/statusstore/file_store_test.go`

## Inferred From Code

- This service is likely operated by CDN/DevOps/Infrastructure teams rather than
  product teams directly.
- It is likely used for manual or operational precaching before/around content
  release events.
- `neptune/precache-agent` likely runs on or near CDN edge nodes and executes
  the actual cache/download work.
- CDN Manager is the source of signed playable URLs used as the precache source.

## Needs Human Validation

- Is this service active in production?
- Who triggers `POST /precache`: humans, an admin panel, release process, or
  automation?
- Is there an authenticated/protected entrypoint in front of this service?
- Which domains/edges run `precache-agent` on port `8081`?
- Should default precache target only hot edges, or should warm/cold/archive
  edges also be supported?
- What is the intended cache-type vocabulary: `hls`, `mp4`, `hls|mp4`, `m3u8`,
  or another canonical set?
- Should CDN Manager `GetUrl` static request fields be moved to configuration?
- Why does `compose.yaml` reference env var names that differ from the current
  config loader?
- What notification mechanism should run when edge status is `failed`?
- What retention/cleanup policy exists for the JSON status store?

## Production Risks / Sensitive Areas

- The service can generate load against edge nodes and origin/CDN paths.
- It returns before background edge calls complete, so callers need status
  tracking rather than treating `202 Accepted` as completion.
- Hardcoded static CDN Manager `GetUrl` request fields exist in code, including
  token-like values; these should be reviewed and moved to configuration if the
  service is production-active.
- The status store is file-backed JSON, so persistence and concurrency behavior
  depend on deployment storage semantics.
- There is no authentication visible in the inspected HTTP server code.
- Failed edge statuses currently log and have a TODO for notification.

## Suggested Knowledge Base Updates

- Treat `neptune/precache-manager` as the confirmed precache orchestration
  service.
- Link it to `neptune/cdn-manager`, `neptune/precache-agent`, and CDN release
  workflows.
- Keep trigger ownership, authentication, target edge policy, and failure
  notification as explicit open questions.
