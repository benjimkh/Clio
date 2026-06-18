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
  - "neptune-cdn-monitoring-manager"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-cdn-monitoring-manager.md
source_sha: c9bcfda4c0ba549214f8a8ad7b899c24a93c5b3e3a68c775cd6346be83dab2c8
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/cdn-monitoring-manager

## Repository

- Namespace: `neptune`
- Repository: `cdn-monitoring-manager`
- Local path: `source-repos/neptune/cdn-monitoring-manager`
- Branch inspected: `main`
- Inspection mode: read-only source scan

## Summary

`neptune/cdn-monitoring-manager` is a Go gRPC edge-selection service. It keeps
in-memory edge state from CDN monitoring workers, classifies content as
hot/warm/cold/archive from SQL Server data, and rewrites CDN/VAST URLs to the
best available `edge-*.filmnet.ir` domain.

This repository appears to be the Edge Manager service consumed by
`neptune/cdn-manager` during playback URL generation.

## Confirmed From Code

### Technology Stack

- Go 1.23.4.
- gRPC.
- SQL Server driver `github.com/denisenkom/go-mssqldb`.
- Protobuf generated Go files are checked in.
- Unit tests use `testing`, `testify`, and `go-sqlmock`.

### Runtime / Deployment

- Dockerfile builds a static Linux binary from `main.go`.
- Final image uses Alpine.
- Dockerfile exposes ports `8080` and `50051`.
- gRPC server listens on port `50051`.

### Configuration

Required environment variables:

- `EDGE_MANAGER_DB_SERVER`
- `EDGE_MANAGER_DB_USER`
- `EDGE_MANAGER_DB_PASSWORD`

No secret values are documented here.

### gRPC APIs

Two protobuf service definitions exist.

`cdn-monitoring-manager-proto/edge-manager.proto` exposes:

- `GetUrl`
- `GetUrls`
- `GetVast`
- `GetVasts`

These methods receive an original URL plus use case and internet price, then
return a URL with the selected edge domain.

`cdn-monitoring-worker-proto/cdn-monitoring-worker.proto` exposes:

- `SyncEdgeInfo`
- `GetEdgeInfo`

`SyncEdgeInfo` receives edge records from a monitoring worker, including ISP/use
case, domain, active connections, edge type, internet price, and data-center
index.

### Edge Selection

Confirmed edge types:

- `hot`
- `warm`
- `cold`
- `archive`

Confirmed internet price categories:

- `Half`
- `Full`

Edge state is stored in memory as per-data-center maps grouped by edge type and
ISP/use case. Incoming edge lists are sorted by active connections. Selection
chooses the best edge for the requested content type, use case, and internet
price; if no exact use-case match exists, it falls back across available edges
for that content type.

### Content Classification

On startup, the service connects to:

- `Filmnet-Scrat`
- `Neptune_CdnManager`

The active code reloads content classifications from `Filmnet-Scrat` every
minute. It classifies content into:

- hot
- warm
- cold
- archive fallback

The SQL queries use FilmNet/Scrat video content, video file, category, and
subscription ticket data to infer content temperature.

### URL Rewriting

The service extracts the content ID from the incoming URL path, determines the
content temperature, selects an edge, and rewrites the host to:

- `edge-<selected-domain>.filmnet.ir`

`GetVast` always selects from hot edges.

### Tests

Test files found:

- `internal/content/content_test.go`
- `internal/utils/utils_test.go`

Tests cover content type lookup and URL/content-ID utility behavior.

## Inferred From Code

- This service is the Edge Manager gRPC service referenced by
  `neptune/cdn-manager`.
- It is probably called during signed HLS/MP4 playback URL generation and VAST
  URL generation to route users to an edge based on content temperature,
  use-case/ISP grouping, internet price, and active connections.
- The monitoring worker that calls `SyncEdgeInfo` is likely a separate repo or
  deployment, possibly `neptune/cdn-monitoring-manager`'s paired worker proto or
  another CDN monitoring component.
- The `Neptune_CdnManager` database connection exists, but edge mapping reload
  from that database is commented out in the inspected code.

## Needs Human Validation

- What is the production service name and hostname for this gRPC service?
- Which deployment owns the monitoring worker that calls `SyncEdgeInfo`?
- How often do CDN monitoring workers send edge active-connection data?
- Which data centers are represented by `DCIndex`?
- Are `hot`, `warm`, `cold`, and `archive` definitions approved by product/CDN
  operations, or are they implementation heuristics?
- Is the `Neptune_CdnManager` database connection still needed while edge
  mapping reload is commented out?
- Is `GetVast` intentionally always routed through hot edges?
- How are edge domains named and registered outside this service?
- What alerts exist if no edge is available for a content type/use case?

## Production Risks / Sensitive Areas

- The service can affect playback routing and CDN load distribution.
- Incorrect edge selection can send users to overloaded or inappropriate edges.
- Stale content classification can route popular content incorrectly.
- Stale monitoring worker data can make active-connection-based routing
  unreliable.
- The service depends on SQL Server and in-memory state; restart warmup behavior
  matters for production availability.

## Suggested Knowledge Base Updates

- Treat `neptune/cdn-monitoring-manager` as the confirmed Go Edge Manager /
  CDN edge-selection service.
- Link it to `neptune/cdn-manager` playback URL generation.
- Keep monitoring worker topology, data-center mapping, and content temperature
  definitions as explicit open questions.
