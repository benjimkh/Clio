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
  - "filmnet-vod-bulkactions"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-bulkactions.md
source_sha: bb9bfce4617896e1c62040ebe3cb80c6c5a7a625d8f8b0dcb60a921cbf42cb3b
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/bulkactions

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/bulkactions`
- Local path: `source-repos/filmnet-vod/bulkactions`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`bulkactions` is a manual .NET console tool for one-off or bulk operational
actions against FilmNet Scrat and CDN Manager databases.

It is not a hosted service or API. The active action is selected by editing
`Program.cs` and running the console application.

## Technology

- C# console application
- .NET 8.0
- SQL Server via `Microsoft.Data.SqlClient`
- Direct SQL queries and updates
- Local file output for stored intermediate data and CSV exports

## Confirmed Responsibilities From Code

- Special-day content operations:
  - mark selected kids/animation/anime/under-age content as free
  - later remove the free-content flag using locally stored IDs
- CDN/video-file analysis:
  - read active CDN Manager video-file metadata
  - find files with multiple subtitles or multiple audio tracks
  - export matching rows to CSV-like output
- MP4 download helper:
  - find related content/file records
  - build FilmNet CDN MP4 URLs
  - download MP4 files to a local `Download` folder

## Operational Actions Observed

`Program.cs` contains commented/manual action calls:

- `KidsDay.Start(ENV.Nightly)`
- `KidsDay.End(ENV.Nightly)`
- `CDNAnalyze.AnalyzeFileFeature(ENV.Nightly)`
- `Download.DownloadMP4(ENV.Prod, VideoQuality.Low, <content-id>)`

The scanned `Program.cs` had the MP4 download helper active for production.

## Data Stores And Dependencies

Confirmed direct SQL Server targets:

- Scrat database
- Neptune CDN Manager database

Environment enum:

- `Nightly`
- `Prod`

Important table/model areas:

- `VideoContents`
- video content categories
- video content tags
- related video content
- CDN Manager `VideoFiles`
- CDN Manager `ServerGroups`

## Content Flag Behavior

Kids Day logic uses the free-content bit flag:

- mark as free: `Flag = Flag | 16`
- remove free: `Flag = Flag & ~16`

The tool excludes already-free content and content tagged/categorized as
exclusive before marking Kids Day candidates as free.

## Local Data Output

Observed local output paths:

- `_data-kids-day-<env>`
- `_data-video-file-analyze-<env>`
- `Download/<slug>-<quality>p.mp4`

## Relationship To Other Systems

Confirmed:

- Reads and writes Scrat catalog/content data.
- Reads CDN Manager video-file data.
- Builds delivery URLs against FilmNet CDN domains.

Inferred:

- Used by backend/operations engineers for temporary campaigns, data checks, or
  emergency/manual content operations.
- Overlaps with functionality that should ideally be moved into safer admin
  workflows if repeated often.

## Production Risk Notes

- The repository contains hard-coded credential-looking SQL connection strings.
  Values were not copied into this knowledge base.
- The tool can update production `VideoContents` directly.
- Actions are controlled by editing source code, increasing the chance of
  accidental production execution.
- SQL is assembled through string interpolation in several places.
- No approval, dry-run, audit logging, or rollback mechanism was visible beyond
  the local Kids Day ID file.
- Local output files may contain operational data and should not be committed.

## Needs Validation

- Current owner and who is allowed to run this tool.
- Whether it is still actively used in production.
- Whether credentials have been removed/rotated.
- Required approval process before running production bulk actions.
- Whether Kids Day/free-content flows should move to a safer admin feature.
- Expected retention/handling for generated CSV and downloaded MP4 files.
- Whether production execution should be blocked by default or require an
  explicit runtime flag.
