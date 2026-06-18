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
  - "content-publishing"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: product-KB/workflows/content-publishing.md
source_sha: c0360d1c16a60639bc55d67c4e0730a8a7759ab0c56b23a9832f852472737322
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Product Workflow: Content Publishing

## Summary

Content publishing is a current cross-panel workflow involving Anil, Anouk,
CDN Manager, transcoder operations, storage/origin/CDN infrastructure, and
manual QA/QC.

## Primary Actor

- Content team

## Systems Involved

- Anil admin panel
- Anouk admin panel
- FTP upload target / transcoder server
- Transcoder
- `scrat/scrat` internal/catalog backend
- `neptune/cdn-manager`
- CDN Manager `Worker.Origin`
- CDN/origin/storage infrastructure
- `filmnet-vod/bulkactions` when manual bulk catalog/CDN operations are used
- `filmnet-vod/thirdpartydataservice` if partner export behavior is affected

## Current Known Flow

1. Content team creates the video content page in Anil.
2. Metadata is entered: tags, categories, images, teasers, and related details.
3. Final video file is not attached during the initial metadata step.
4. Content team uploads the master MP4 file to the transcoder server via FTP.
5. Content team creates a video file record in Anouk.
6. Content team adds audio tracks and subtitles in Anouk.
7. CDN Manager owns the transcode lifecycle.
8. Active worker is `Worker.Origin`.
9. Active transcode queue is `neptune_cdn_manager_transcode_video_file`.
10. Transcoder exports 480p, 720p, 1080p, and 2K outputs.
11. Content team returns to Anil.
12. Content team links the transcoded file to the video content row.

## Product Risks

- Manual cross-panel workflow can cause publishing delays.
- Wrong final file linkage can break playback.
- Missing audio/subtitle setup before transcode can cause rework.
- FTP/transcoder failure can block publishing.
- Admin panel migration can break established operations if not mapped first.
- Third-party exports may expose changed catalog/playback URL behavior to
  partners.
- Manual bulk tools are high risk and require approval, dry-run, audit, and
  rollback planning.

## Product Spec Requirements

Any spec touching content publishing must explicitly state whether it affects:

- metadata
- taxonomy/tags/categories
- images/teasers
- video-file creation
- audio tracks
- subtitles
- transcode profile
- file lifecycle state
- final Anil linkage
- CDN placement/cache warming
- playback URL generation
- third-party catalog export
- admin panel migration
- QC/preview process

## Open Product Questions

- Is transcode fully automatic after Anouk record creation or manually
  triggered?
- What are the canonical video-file lifecycle states?
- Can subtitles/audio tracks be edited after transcode?
- How exactly does Anil file linkage map to CDN Manager video-file records?
- Should partner exports update automatically after content publish changes?
- What is the final unified-admin version of this workflow?
