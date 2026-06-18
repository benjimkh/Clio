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
  - "filmnet-vod-thirdpartydataservice"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-thirdpartydataservice.md
source_sha: b6427528adcc8274d73d41b39f2130dc6d3f34d981e5a9ecb39e278338d6c5f2
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/thirdpartydataservice

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/thirdpartydataservice`
- Local path: `source-repos/filmnet-vod/thirdpartydataservice`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`thirdpartydataservice` is a .NET API that exports FilmNet catalog/content data
to approved third-party clients. It periodically reads Scrat catalog data and
CDN Manager video-file metadata from SQL Server, builds in-memory content and
sitemap pools, and serves paginated JSON responses.

It also generates signed MP4 download URLs for exported content using CDN JWT
tokens.

## Technology

- C# / ASP.NET Core
- Dapper / SQL Server
- Consul configuration helper
- Fixed-window rate limiting
- Swagger in development
- Dockerfile for deployment

## Confirmed Responsibilities From Code

- Periodically fetch active/published content from Scrat SQL Server.
- Fetch primary video-file metadata from CDN Manager SQL Server.
- Fetch categories, people/casts, images, and sitemap data.
- Exclude configured content IDs.
- Exclude blacklisted category IDs, including categories annotated in source as
  Iran/Iranian, FilmNet exclusive, and cinema online.
- Generate third-party content feed objects containing:
  - Persian and English titles
  - summary/description
  - publish date
  - IMDb rank and URL
  - content/series/season IDs
  - country, tags, genres, age range
  - cover/poster URLs
  - duration
  - cast information
  - signed file URL and inferred quality
- Generate sitemap items from published content.
- Serve content list through an API-key route.
- Serve sitemap data through a separate route.

## API Surface

### Content Export

- `GET /v1/{apiKey}/content/list?skip={skip}&take={take}`

Behavior:

- `take` is capped at `200`.
- API key is matched against configured `APIClients`.
- Invalid API keys return forbidden.
- Empty/unready data pool returns unprocessable entity.
- Response includes data identifier, data update time, total count, filtered
  count, and items.
- Route uses a fixed-window rate limiter named `Content`.

### Sitemap

- `GET /sitemap?skip={skip}&take={take}`

Behavior:

- Returns sitemap entries from the in-memory sitemap pool.
- Hidden from API explorer.

### Diagnostics

- `__AboutController` exists for operational diagnostics.

## Data Sources

Confirmed SQL sources:

- Scrat SQL Server:
  - `VideoContents`
  - `VideoContentFiles`
  - `VideoContentCategories`
  - `Categories`
  - `VideoContentPersonRoles`
  - `PersonRoles`
  - `Persons`
  - `ImageFiles`
- CDN Manager SQL Server:
  - `VideoFiles`
  - `ServerGroups`

## CDN Download URL Generation

Generated URL shape:

- `https://{edge}.filmnet.ir/v5/{jwt}/{contentId}_1_{userId}/{serverGroup}/mp4/{basePath}/{qualityFile}`

The JWT payload includes:

- expiry
- content ID
- owner/user ID
- primary flag
- free-access flag
- cinema-online flag
- server group
- base path
- edge domain name

Configuration controls the edge domain list, JWT secret, JWT lifetime, and link
owner user ID.

## Runtime Behavior

- On application start, `ContenteFetcher.FetchContentsAsync` is launched in a
  background task.
- The fetcher runs forever with a five-hour delay between cycles.
- Data is stored in static in-memory pools:
  - `ContentDataPool`
  - `SitemapPool`
- Data identifier is derived from the current date/hour.

## Configuration

Important config keys by name only:

- `ScratSQLConnnectionString`
- `CDNManagerSQLConnnectionString`
- `ExcludeVideoContentIdList`
- `DownloadUrlEdgeList`
- `JWTTokenSecret`
- `JWTTokenLifetime`
- `LinkOwnerUserId`
- `APIClients`
- `RateLimitCallApiOnceEachSec`
- `RestPort`
- `Ip`
- `AboutControllerRateLimiter:*`

Configuration follows the common FilmNet pattern:

- `standalone`: local `appsettings.json`
- debug: local Consul config
- `stage`: stage Consul config
- `kuber`: develop Consul config
- `kuber-prod`: mounted `config/appsettings.json`
- default non-debug: Consul config

## Relationship To Other Systems

Confirmed:

- Reads catalog/source metadata from Scrat.
- Reads video-file/CDN metadata from CDN Manager.
- Produces signed FilmNet CDN download URLs.

Inferred:

- Used for controlled data sharing with external/partner clients.
- May overlap with SEO/sitemap data export needs.

## Production Risk Notes

- This service can expose catalog and signed media download URLs to third
  parties; API-key management and JWT lifetime must be tightly controlled.
- Source includes credential-looking SQL connection strings and JWT-related
  config names/values in appsettings. Values were not copied into this knowledge
  base.
- In-memory static data pools mean restart/warmup behavior matters.
- The background fetch task is started manually with `Task.Run`; lifecycle and
  failure supervision should be validated.
- Random edge selection is used for generated download URLs.

## Needs Validation

- Active third-party clients and approval process.
- Whether exported content should exclude all currently blacklisted categories.
- Backend owner for API key issuance and rotation.
- CDN JWT lifetime policy for third-party downloads.
- Production URL and deployment topology.
- Whether feed refresh every five hours is still the intended SLA.
- Failure alerts if fetch cycle fails or data pool is empty.
