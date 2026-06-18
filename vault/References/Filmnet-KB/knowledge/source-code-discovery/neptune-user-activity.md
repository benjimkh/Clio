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
  - "neptune-user-activity"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-user-activity.md
source_sha: adb2f9af7878247cb482b0e01c5a3f4ac76677f56fe7c2b9cc5eefe886f4ee37
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/user-activity

## Repository

- Namespace: `neptune`
- Repository: `user-activity`
- Local path: `source-repos/neptune/user-activity`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`neptune/user-activity` is a .NET 7 service for FilmNet user activity features:
content bookmarks, content ratings, and content comments. It exposes an HTTP
admin/comment API and gRPC services for bookmarks and ratings based on the
shared `neptune/grpc-contract` user-activity protobuf contracts.

The service uses SQL Server for persistence, Redis/RedLock for distributed
locking, RabbitMQ publishers for user-activity messages, Consul-backed
configuration, Sentry logging, and a REST client to the video-content API for
admin comment enrichment.

## Confirmed From Code

### Technology Stack

- .NET 7.
- ASP.NET Core Web API.
- gRPC server.
- Entity Framework Core for migrations and DbContext.
- Dapper for stored-procedure and SQL query paths.
- MediatR for command/query handling and domain events.
- SQL Server.
- Redis with RedLock.
- RabbitMQ publisher helpers.
- Consul configuration helper.
- Sentry logging.
- Swagger.

### Runtime / Deployment

- Solution file: `UserActivity.sln`.
- Main API project: `src/Presentation/Api/Api.csproj`.
- Dockerfile: `src/Presentation/Api/ci/Dockerfile`.
- Docker runtime image is an internal FilmNet/Scrat .NET ASP.NET 7 image.
- Container timezone is set to `Asia/Tehran`.
- Container runs as a non-root `app` user.
- Kestrel listens on separate configurable gRPC and REST ports.
- Default standalone config uses gRPC port `600` and REST port `400`.
- Production-like config is loaded through Consul or `config/appsettings.json`
  depending on `DEPLOY_ENV`.

### Configuration

Configuration sources include:

- `appsettings.json` for standalone mode.
- `ConsulConfigurations-Local.json` for debug/local.
- `ConsulConfigurations-Develop.json` for `kuber`.
- `ConsulConfigurations.json` for default non-debug.
- `config/appsettings.json` for `kuber-prod`.
- environment variables.

Important configuration keys found:

- `ConnectionStrings:UserActivityDb`
- `ConnectionStrings:Rabbit`
- `ConnectionStrings:Redis`
- `Url:Ip`
- `Url:GrpcPort`
- `Url:RestPort`
- `VideoContentService:Grpc.V3:BaseUrl`
- `VideoContentService:Rest.V2:BaseUrl`
- `RateCalculationOptions:CalculationInterval`
- `RateCalculationOptions:PublishRateInterval`
- `DefaultRateOptions:DefaultRate`
- `DefaultRateOptions:DefaultTotalRate`
- `DefaultRateOptions:MinRate`
- `Logging:Sentry`

No secret values are documented here.

### HTTP Endpoints

Confirmed REST endpoints:

- `GET /__health`
- `GET /__about/version`
- `GET /content-comments`
- `GET /content-comments/{id}`
- `PUT /content-comments/{id}`

The visible REST controller surface is focused on admin/moderation access to
content comments.

### gRPC Endpoints

Confirmed active gRPC services registered in `Startup`:

- `ContentBookmarkGrpcService`
- `ContentRateGrpcService`

`ContentBookmarkGrpcService` supports:

- create bookmark
- delete bookmark
- list bookmarks
- check whether a bookmark exists

`ContentRateGrpcService` supports:

- set rate
- get content rate
- get series rate

Comment gRPC and older Scrat-specific gRPC service files exist but are commented
out and are not registered in the inspected `Startup`.

### Domain Model / Persistence

`UserActivityDbContext` includes:

- `ContentBookmarks`
- `ContentRates`
- `ContentComments`
- `ContentCommentInteractions`
- `SendRateCheckPoints`
- `ContentRateAverages`

Entity table mappings include:

- bookmarks to `UserContentBookmarks`
- rates to `UserContentRates`
- comments to `ContentComments`

Indexes and constraints found:

- bookmarks have a unique filtered index on `(ProfileId, VideoContentId)` where
  `IsDeleted = 0`
- rates have a unique index on `(ProfileId, ContentId)`

Command/query paths use both EF repositories and Dapper/stored procedures.
Stored procedures referenced include:

- `SP_UpsertUserContentBookmark`
- `SP_UpsertUserContentRate`
- `SP_CalculationRate`

### Comments Workflow

Comment entities include:

- user MSISDN
- user name/avatar
- video content ID
- content type
- comment text
- spoiler flag
- moderation/review status
- improper-word flag
- like/dislike counts

Comments are created in `Pending` status. When a comment is updated to approved,
the domain raises `ApprovedCommentEvent`, and the application publishes an
`ApprovedCommentMessage` through RabbitMQ.

Admin comment listing enriches comment rows with video-content titles by calling
the configured video-content REST API.

### Ratings Workflow

Ratings support:

- unknown
- like
- dislike

Rates are written through `SP_UpsertUserContentRate`, then
`SP_CalculationRate` is called with default-rate options.

Background service classes exist for:

- calculating aggregate content-rate averages
- publishing changed rate averages through RabbitMQ

However, no `AddHostedService` registration was found in the inspected
`Startup`, so whether these hosted services run in production needs validation.

### Messaging

RabbitMQ publisher registrations exist for:

- create bookmark message
- delete bookmark message
- content rate message
- approved comment message

The bookmark event handlers appear commented out in the inspected code, while
approved comment publishing is active through the domain event handler.

### Tests

No test project was found in the inspected repository tree.

## Inferred From Code

- This service implements at least the bookmark and rating contracts from
  `neptune/grpc-contract`.
- It likely backs client-facing features such as bookmarks/favorites, likes or
  dislikes, series/episode rating state, and comment moderation.
- The REST `content-comments` API is likely consumed by Anouk/backoffice through
  the backoffice gateway.
- Because comment creation gRPC is commented out, public comment submission may
  be disabled, implemented elsewhere, or not visible in the active startup path.
- The mixed EF and stored-procedure/Dapper paths suggest an incremental
  migration or performance-oriented rewrite.

## Needs Human Validation

- Is `neptune/user-activity` active in production?
- Is `develop` the production source branch?
- Which clients/services call the bookmark and rating gRPC APIs?
- Is the REST comment API exposed through `neptune/backofficeapigateway` and
  Anouk?
- Where is public comment creation handled, if comment gRPC is not active?
- Are `ContentCommentGrpcService` and `*ScratGrpcService` files intentionally
  retired?
- Are rate aggregation hosted services registered in another deployment path, or
  currently inactive?
- What is the official relationship between user activity messages and downstream
  catalog/search/recommendation systems?
- Which team owns comment moderation policy and improper-word detection?
- Are stored procedures versioned/deployed with this repo or managed by DBA?
- What automated test strategy should cover bookmark/rating/comment behavior?
- Should secrets in standalone `appsettings.json` be removed and rotated?

## Production Risks / Sensitive Areas

- The repository contains credential-looking values in `appsettings.json`; those
  values were not copied into this knowledge base and should be reviewed,
  removed, and rotated if real.
- User activity contains personal and behavioral data such as user IDs, profile
  IDs, MSISDN, comments, device/client context, and content interaction history.
- The service mixes REST, gRPC, EF, Dapper, stored procedures, Redis locks, and
  RabbitMQ publishing, so production changes can affect multiple integration
  paths.
- Visible automated tests were not found.
- Some service files are commented out, which creates ambiguity about active vs.
  retired API surfaces.
- Hosted rate jobs exist in code but do not appear registered in the inspected
  startup path.

## Suggested Knowledge Base Updates

- Treat `neptune/user-activity` as the confirmed service for bookmarks, content
  ratings, and comment moderation/activity.
- Link it to `neptune/grpc-contract`, `scrat/scrat`, Anouk/backoffice, RabbitMQ,
  SQL Server, Redis, and video-content/catalog APIs.
- Keep active API surface, hosted job registration, stored-procedure ownership,
  and secret cleanup as explicit validation questions.
