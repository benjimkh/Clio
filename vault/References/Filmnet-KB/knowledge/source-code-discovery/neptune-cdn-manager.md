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
  - "neptune-cdn-manager"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-cdn-manager.md
source_sha: dd8ae4ef4d11d0f1f38f1bb2e3c4c648f65a393653ba8f66db0030b06e27e9c4
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/cdn-manager

## Repository

- Namespace: `neptune`
- Repository: `cdn-manager`
- Local path: `source-repos/neptune/cdn-manager`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`neptune/cdn-manager` is a CDN/video-file management service. It owns video file
records, transcode profiles, origin/backup/edge/server-group configuration,
CDN-authenticated playback URL generation, CDN reports, and multiple worker
processes for transcoding/uploading/origin/stat tasks.

This repository appears to back Anouk's `/cdn-manager-service` domain and is
also used by playback and VAST-related flows for video file URLs.

## Confirmed From Code

### Solution / Projects

The solution file is `CdnManager.sln`.

Main projects include:

- `Internal.Api`
- `Api`
- `Api.Auth`
- `Worker.Origin`
- `Worker.Stats`
- `Worker.Office`
- `Worker.Office.Uploader`
- `Worker.DataPorter`
- `Worker.TranscodedJournalVideo`
- `StorageMonitorAgent`
- `VideoFilesInfo`
- `Application`
- `Application.Contract`
- `MessageContract`
- `Domain`
- `Common`
- `CdnManager.MessageConsumerHelper`

Most active projects target .NET 7. `Worker.DataPorter` targets .NET 5,
`StorageMonitorAgent` targets .NET 8, and `VideoFilesInfo` targets
`net7.0-windows`.

### Technology Stack

- .NET.
- ASP.NET Core.
- gRPC.
- MediatR.
- Entity Framework Core and SQL Server.
- Dapper in helper/agent areas.
- Redis and distributed locks.
- RabbitMQ/EasyNetQ through Neptune message broker helpers.
- Consul key/value configuration helper.
- Sentry.
- Elasticsearch/NEST for reporting/search-related paths.
- FluentFTP.
- FFMPEG/media analyzer gRPC integration.
- IP locator gRPC SDK.
- Edge manager gRPC integration.
- Mapster.

### Runtime / Deployment

Dockerfiles were found for:

- `Internal.Api`
- `Api`
- `Api.Auth`
- `Worker.Origin`
- `Worker.Stats`

GitLab CI includes shared templates from `iac/cicd`:

- `cdn-manager/cdn-manager-build.yml`
- `cdn-manager/cdn-manager-dockerize.yml`
- `cdn-manager/cdn-manager-deploy.yml`
- `cdn-manager/cdn-manager-internal-build.yml`
- `cdn-manager/cdn-manager-internal-dockerize.yml`
- `cdn-manager/cdn-manager-internal-deploy.yml`

The repository has a `Proto` submodule pointing to `neptune/grpc-contract` on
the `prod` branch.

Runtime configuration uses local JSON in development/standalone cases, Consul
key/value configuration in several services, and mounted Kubernetes config JSON
for some workers.

### Internal Admin API

`Internal.Api` exposes REST controllers for admin/backoffice use:

- `backup-servers`
- `origin-servers`
- `server-groups`
- `transcode-profile`
- `transcode-profile-detail`
- `video-files`
- `video-files-Details`
- `reports`
- `cache_Data`
- `__about`
- `__health`

Confirmed internal capabilities include:

- manage backup servers
- manage origin servers
- manage server groups
- assign origin servers and backup servers to server groups
- manage transcode profiles and profile details
- create, update, patch, inspect, retry, analyze, and list video files
- inspect video file details
- expose memory cache data
- expose top-hit content reports and bandwidth reports

### gRPC API

`Api` exposes `CdnMangerService` through gRPC.

Confirmed gRPC capabilities include:

- get video file by ID/unique ID
- list ready video files
- generate signed HLS URLs
- generate signed MP4 URLs
- generate free-access HLS URLs
- generate free-access MP4 URLs
- return subtitle/VTT and opening/closing credit metadata
- optionally rewrite generated URLs through Edge Manager gRPC

### CDN Auth API

`Api.Auth` exposes CDN auth validation routes:

- `GET /v5/{jwtToken}/{descriptor}/{serverGroup}/{**filePath}`

The route validates CDN V5 URLs and returns no content on success. On failure it
returns structured auth failure metadata and sets an `x_auth_failed` response
header.

### Workers / Tools

Confirmed worker/tool projects:

- `Worker.Origin`: consumes origin/upload-related video file messages and
  performs FTP/upload/transcoding workflow steps.
- `Worker.Stats`: updates edge server bandwidth/stat data.
- `Worker.DataPorter`: migration/porting worker from Scrat-era video file data
  into CDN Manager data.
- `Worker.Office` and `Worker.Office.Uploader`: office/upload workflow workers;
  exact production role needs validation.
- `Worker.TranscodedJournalVideo`: hosted worker around transcoded journal video
  processing; exact production role needs validation.
- `StorageMonitorAgent`: monitors storage/origin state and can mark an origin as
  deleted.
- `VideoFilesInfo`: Windows desktop/tooling project.

Confirmed RabbitMQ message contracts/consumers include:

- `CreateVideoFileMessage`
- `AddSubtitleToVideoFileMessage`
- `NormalizeVideoFileMessage`
- `ReadyToServeVideoFileMessage`
- `RelocateVideoFileMessage`
- `TranscodeVideoFileMessage`
- `TranscodeCPUVideoFileMessage`
- `UploadToBackupServerVideoFileMessage`
- `UploadToOriginServerVideoFileMessage`
- `UploadToDataCentersServerVideoFileMessage`
- `UploadToOtherOriginServerReplicaMessage`
- `VideoTranscodingErrorMessage`

### Domain Model / Data

Confirmed domain areas:

- video files
- video file CDN status
- transcode profiles
- transcode profile details
- origin servers
- backup servers
- edge servers
- server groups
- server group origin/backup assignments
- CDN data centers
- FTP connection credentials
- signed CDN URL/auth model

`CdnManagerDbContext` contains entities for:

- `VideoFiles`
- `TranscodeProfile`
- `TranscodeProfileDetail`
- `OriginServers`
- `BackupServers`
- `ServerGroups`
- `CdnDataCenters`
- `VideoFileCdnStatus`
- `ServerGroupOriginServers`
- `ServerGroupBackupServers`
- `Edges`

### Data Stores / Integrations

Confirmed dependencies by configuration/code:

- SQL Server
- Redis
- RabbitMQ
- Consul
- Sentry
- Elasticsearch
- FFMPEG/media analyzer gRPC service
- IP locator gRPC service
- Edge Manager gRPC service
- Video contents REST service
- FTP/origin/backup storage servers
- `neptune/grpc-contract`

### Tests

No dedicated test project was found in the initial scan. xUnit and Moq package
versions exist in shared build targets, but no clear production test suite was
found.

## Inferred From Code

- This repository likely owns Anouk's `/cdn-manager-service` route prefix.
- `Internal.Api` is likely exposed to Anouk through the backoffice gateway.
- `Api` gRPC is likely consumed by Scrat/public API, VAST, and playback-related
  backend services to generate playable CDN URLs.
- `Api.Auth` likely backs nginx/auth-request style playback URL authorization
  for V5 CDN URLs.
- CDN Manager is a key bridge between catalog video file records, transcoding,
  storage/origin placement, and playback delivery.

## Needs Human Validation

- Which production hostnames route to `Internal.Api`, `Api`, `Api.Auth`,
  `Worker.Origin`, and `Worker.Stats`?
- Does `neptune/backofficeapigateway` route `/cdn-manager-service` to
  `Internal.Api`?
- Which services call `Api` gRPC directly?
- Is `Api.Auth` used by nginx edge, nginx origin, or another auth-request layer?
- Which worker projects are active in production today?
- Which transcode/upload message queues are active today?
- What is the current relationship between CDN Manager and `scrat/scrat` video
  file data?
- What is the current relationship between CDN Manager and `neptune/vast` video
  file URL generation?
- Which team owns edge/origin/server-group changes?
- What is the official automated test strategy for CDN Manager?

## Production Risks / Sensitive Areas

- The service affects playback URL generation and CDN delivery availability.
- Errors in CDN auth validation can block playback or allow unintended access.
- Worker/message failures can leave video files stuck in upload/transcode states.
- Origin/backup/server-group changes can affect production delivery.
- Configuration files contain connection strings and secret-like values. These
  values must not be copied into the knowledge base.

## Suggested Knowledge Base Updates

- Treat `neptune/cdn-manager` as the confirmed CDN/video-file/transcoding and
  playback URL management backend.
- Link it to Anouk CDN manager/video file/transcode profile workflows.
- Link it to playback delivery, VAST video-file URL usage, and Scrat/video file
  migration questions.
