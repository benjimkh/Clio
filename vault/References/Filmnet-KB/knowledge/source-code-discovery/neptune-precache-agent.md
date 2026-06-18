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
  - "neptune-precache-agent"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-precache-agent.md
source_sha: 7959882a37f9263ad62aea0b29b185684aaa33f08c98850b119cd032e869f370
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/precache-agent

## Repository

- Namespace: `neptune`
- Repository: `precache-agent`
- Local path: `source-repos/neptune/precache-agent`
- Branch inspected: `main`
- Inspection mode: read-only source scan

## Summary

`neptune/precache-agent` is a Go HTTP agent intended to run on FilmNet CDN edge
servers. It receives cache-warming commands from `neptune/precache-manager`,
fetches HLS playlists, media segments, subtitles, iframe playlists, and MP4
URLs through the edge-local path, and reports cache status back to the manager.

The implementation streams downloaded bytes to discard. It does not write media
files to its own application storage; its likely purpose is to warm nginx/CDN
cache layers by forcing HTTP GETs through the configured local edge address.

## Confirmed From Code

### Technology Stack

- Go 1.21.
- HTTP server using the standard library.
- Minimal third-party dependency: `github.com/joho/godotenv`.
- Docker multi-stage build.
- Unit tests for downloader behavior and FilmNet URL pattern parsing.

### Runtime / Deployment

- Main service entrypoint is `cmd/agent`.
- Local/test CLI entrypoint is `cmd/cli`.
- Default HTTP listen address is `:8081`.
- Docker runtime uses Alpine and runs as a non-root `agent` user.
- `Makefile` builds Linux `amd64` binaries by default for edge deployment.

### Configuration

Required environment variables:

- `LOCAL_IP`

Optional/defaulted environment variables:

- `MANAGER_URL`
- `LISTEN_ADDR`
- `AGENT_ID`
- `HEARTBEAT_INTERVAL`
- `MAX_RETRIES`
- `RETRY_DELAY`
- `DOWNLOAD_TIMEOUT`
- `MAX_CONCURRENT_DOWNLOADS`
- `LOG_LEVEL`
- `LOG_FORMAT`

No secret values are documented here.

### HTTP Endpoints

Confirmed agent endpoints:

- `GET /healthz`
- `POST /api/v1/cache`

`POST /api/v1/cache` accepts JSON containing:

- `url`
- `cache_type`
- backward-compatible `type`

Allowed cache types are:

- empty string / `both`
- `mp4`
- `m3u8`

The endpoint returns `202 Accepted` immediately and runs the cache operation in
a background goroutine.

### Manager Callback Flow

The agent sends cache status updates to the manager at:

- `<MANAGER_URL>/edge/status`

Status values are:

- `downloading`
- `completed`
- `failed`

Completed status includes optional aggregate fields such as total bytes, MP4
file count, TS segment count, and duration fields.

The manager client also supports heartbeat posting to `<MANAGER_URL>/heartbeat`,
but the inspected `cmd/agent` entrypoint does not currently start the heartbeat
service. `internal/heartbeat` contains a TODO-only implementation.

### Cache-Warming Behavior

Confirmed behavior:

- Replaces the source URL host with `LOCAL_IP` before downloading.
- Parses M3U8 playlists recursively with a maximum recursion depth of 5.
- Collects nested M3U8 playlists and media references.
- Downloads `.ts`, `.m4s`, `.vtt`, and `.webvtt` playlist items.
- Extracts `URI` attributes from HLS tags such as `#EXT-X-MEDIA` and
  `#EXT-X-I-FRAME-STREAM-INF`.
- Derives MP4 candidates from FilmNet M3U8 URL patterns by replacing known HLS
  path segments with `/mp4/` and extracting quality filenames such as
  `1080.mp4`, `720.mp4`, or `1080HQ.mp4`.
- Supports `mp4`, `m3u8`, or both cache stages.
- Runs MP4 and M3U8 stages concurrently when both are enabled.
- Uses retry/backoff logic for downloads.
- Cancels stalled reads after 30 seconds without byte activity.
- Streams response bodies to discard to trigger cache population.

### Tests

Test coverage exists for:

- successful M3U8 segment discovery/download
- playlist retry behavior
- failure after retry exhaustion
- FilmNet MP4 URL extraction patterns
- host replacement with local IP
- subtitle playlist and VTT discovery
- iframe playlist discovery
- recursive playlist cycle avoidance

## Inferred From Code

- This repository is the edge-side worker paired with
  `neptune/precache-manager`.
- It is likely deployed on or beside CDN edge nodes, where `LOCAL_IP` routes
  HTTP GETs through the local nginx/CDN stack.
- It likely warms existing HTTP cache layers rather than managing an independent
  persistent media cache.
- The cache workflow is operational/CDN-facing, not customer-facing.

## Needs Human Validation

- Is `precache-agent` active in production?
- Which edge hosts or data centers run it?
- What should `LOCAL_IP` point to on each edge: nginx edge, ATS shield, origin,
  or another local listener?
- Is port `8081` exposed only internally from `precache-manager`?
- Should `/api/v1/cache` require authentication, network allowlisting, or both?
- Should heartbeat reporting be enabled in `cmd/agent`?
- Is the intended progress scale `0..1` or `0..100`?
- Should retry status updates be sent to manager? The current retry callback
  logging path does not call the configured manager-status hook.
- Should `MAX_CONCURRENT_DOWNLOADS` be enforced? It is configured but not
  visibly used in the inspected downloader flow.
- What is the canonical cache-type vocabulary between manager and agent:
  `hls`, `m3u8`, `mp4`, `both`, or another standard?

## Production Risks / Sensitive Areas

- The service can generate significant edge/origin traffic because it performs
  real HTTP GETs for every discovered playlist item and MP4 candidate.
- The agent exposes a cache-triggering endpoint with no authentication visible
  in the inspected HTTP server code.
- Completion means the GET stream finished, not necessarily that every
  downstream CDN/cache tier retained the object.
- Heartbeat support appears incomplete or not wired into the main agent.
- Retry status reporting to the manager appears incomplete because the retry
  callback invocation is commented out in the agent sink.
- TLS verification is disabled in the downloader HTTP transport.

## Suggested Knowledge Base Updates

- Treat `neptune/precache-agent` as the confirmed edge-side cache-warming agent.
- Link it to `neptune/precache-manager`, CDN edge topology, and content release
  workflows.
- Keep deployment topology, endpoint protection, heartbeat behavior, and cache
  semantics as explicit open questions.
