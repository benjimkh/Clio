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
source_path: knowledge/workflows/content-publishing.md
source_sha: 64bdca6e95d052059ab27d0c08d2270c43713b8adc92dc3905fad9d7d76f3a23
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Content Publishing Workflow

## Summary

Current known workflow for publishing new content and connecting it to
transcoded video files.

Primary actor:

- content team

Systems involved:

- Anil admin panel
- Anouk admin panel
- FTP upload target / transcoder server
- transcoder
- `scrat/scrat` internal/catalog backend
- `neptune/cdn-manager`
- CDN Manager `Worker.Origin`
- CDN/origin/storage infrastructure
- `filmnet-vod/bulkactions` for manual catalog/CDN operations when used
- `filmnet-vod/thirdpartydataservice` if partner/content export behavior is
  affected

Backend ownership:

- Mohammad Allah Verdi ("Mohammad CDN") owns CDN Manager and transcoder-related
  backend work.
- The current Anil/Anouk split is transitional; the target direction is a single
  new admin panel replacing both surfaces.

## Workflow Steps

1. Content team creates the video content page in Anil with movie metadata.
2. Metadata includes tags, categories, images, teasers, and other metadata.
3. The final video file itself is not attached in this initial Anil step.
4. Content team uploads the master MP4 file to the transcoder server via FTP.
5. Content team creates a video file record in Anouk.
6. Content team adds required audio tracks and subtitles in Anouk for the file
   that will be transcoded.
7. CDN Manager owns the transcode lifecycle. The active worker is
   `Worker.Origin`, and the active transcode queue is
   `neptune_cdn_manager_transcode_video_file`.
8. Transcoder exports multiple resolution outputs:
   - 480p
   - 720p
   - 1080p
   - 2K
9. Each output resolution should include the required audio and subtitle assets.
   Audio/subtitle validation is currently manual.
10. After transcoding, content team returns to Anil.
11. In the video contents file panel, content team links the transcoded file to
    the video content row through a dropdown containing transcoded file names.

## Risks

- Manual cross-panel workflow can cause publishing delays.
- Wrong file linkage can affect playback availability.
- FTP upload or transcoder availability can block publishing.
- Missing audio/subtitle setup before transcoding can require rework.
- Naming mismatch between transcoded files and Anil dropdown entries can cause
  operational errors.
- CDN Manager, Scrat catalog data, and Anil final linkage can drift if migration
  or synchronization paths fail.
- Changes should be checked specifically against active CDN Manager
  `Worker.Origin` behavior.
- Manual bulk tools such as `filmnet-vod/bulkactions` can directly modify Scrat
  content flags and read CDN Manager video-file data. They require explicit
  approval and rollback planning before production use.
- Third-party data export may expose catalog/playback URL state to partners; any
  publishing workflow change that changes exported fields or signed URL behavior
  should include partner/API impact review.

## Product Manager Notes

- Content publishing changes may affect Anil, Anouk, transcoder operations, and
  playback availability.
- Metadata, subtitles, audio tracks, transcode automation, and file-linking
  features must be checked against this workflow.
- The final file-linking step is critical because playback availability may
  depend on it.
- If transcoding fails on GPU, the system retries on CPU.
- Origin servers store master and transcoded files.
- There is no staging/preview before production visibility, but the admin panel
  has a player used for QC/review.
- Product specs that touch content publishing should explicitly identify whether
  the change affects metadata, video-file lifecycle, transcode profile, subtitle/
  audio setup, CDN placement, or playback URL generation.

## Unknowns

- whether transcoding is fully automatic after Anouk record creation or requires
  manual trigger
- complete canonical video-file lifecycle states
- whether the final playback format is HLS, MP4, or both for this workflow
- whether subtitles/audio tracks can be edited after transcode
- how Anil video content file linkage maps to CDN Manager video-file records
- whether `Worker.DataPorter` migration paths are still active or historical
- whether third-party catalog export should be updated automatically after
  content publish changes
