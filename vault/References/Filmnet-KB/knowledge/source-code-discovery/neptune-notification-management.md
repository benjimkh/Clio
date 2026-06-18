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
  - "neptune-notification-management"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-notification-management.md
source_sha: ec88d90194a8d8727920ea1f3e025e8325bcf5474b6cded17a3427101916cb45
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/notification-management

## Repository

- Namespace: `neptune`
- Repository: `notification-management`
- Local path: `source-repos/neptune/notification-management`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`neptune/notification-management` is a .NET 7 notification service focused on
SMS delivery. It manages notification patterns/templates, exposes the shared
`SmsService` gRPC contract for sending pattern-based SMS, supports REST APIs for
notification-pattern administration, accepts InTrack SSP bulk SMS requests, and
uses Hangfire to deliver queued InTrack messages through Asiatech.

The service integrates with SQL Server, Consul configuration, Sentry, Hangfire,
and multiple SMS providers: Atieh, Mediana, Kavenegar, KavenegarFree, and
Asiatech for the InTrack SSP flow.

## Confirmed From Code

### Technology Stack

- .NET 7.
- ASP.NET Core Web API.
- gRPC server.
- Entity Framework Core.
- Dapper.
- MediatR.
- SQL Server.
- Hangfire with SQL Server storage.
- Consul configuration helper.
- Sentry logging.
- Swagger.
- Mapster.
- Hashids.

### Runtime / Deployment

- Solution file: `Neptune.Notification.sln`.
- Main API project: `src/Presentation/Api/Api.csproj`.
- Dockerfile: `src/Presentation/Api/ci/Dockerfile`.
- Docker runtime image is an internal FilmNet/Scrat .NET ASP.NET 7 image.
- Container timezone is set to `Asia/Tehran`.
- Kestrel listens on configurable REST and gRPC ports.
- Default standalone config uses REST port `5000` and gRPC port `5001`.
- Configuration can come from standalone `appsettings.json`, Consul, or
  `config/appsettings.json` for `kuber-prod`.

### Configuration

Important configuration keys found:

- `ConnectionStrings:MSSQL`
- `Url:Ip`
- `Url:GrpcPort`
- `Url:RestPort`
- `Logging:Sentry`
- `SmsProviders:Atieh`
- `SmsProviders:Mediana`
- `SmsProviders:Kavenegar`
- `SmsProviders:KavenegarFree`
- `SmsService:ActiveProviders`
- `InTrackSSP:Asiatech`
- `InTrackSSP:Clients`
- `AboutControllerRateLimiter`

No secret values are documented here.

### HTTP Endpoints

Confirmed REST endpoints:

- `GET /__about/version`
- `GET /__about/info/{versionString}`
- `GET /__about/exception/{versionString}`
- `POST /notification-pattern`
- `GET /notification-pattern/{id}`
- `GET /notification-pattern`
- `PUT /notification-pattern/{id}`
- `DELETE /notification-pattern/{id}`
- `POST /InTrackSSP/send`

The `__about` controller has configurable fixed-window rate limiting.

`POST /InTrackSSP/send` checks a `ClientSecretKey` request header against
configured clients before accepting messages.

### gRPC Endpoints

Confirmed active gRPC service:

- `NotificationGrpcService`, implementing `SmsService` from
  `neptune/grpc-contract`.

Supported gRPC methods:

- `SendByPattern`
- `BulkSendByPattern`

`SendByPattern` validates `PatternId`, maps request parameters to a command, and
sends SMS through the notification-pattern workflow.

`BulkSendByPattern` reads a client-streaming request and sends each message by
pattern.

### Notification Pattern Workflow

Notification pattern entities include:

- title
- text pattern
- valid parameters extracted from `%ParameterName%` placeholders
- third-party provider references/pattern codes

Pattern management supports create, update, delete, get by ID, and list.

When sending by pattern:

- the service loads the notification pattern
- replaces valid placeholders with request parameter values
- sends through active providers in configured order
- logs SMS send attempts/responses

### SMS Providers

Provider integrations found:

- Atieh
- Mediana
- Kavenegar
- KavenegarFree
- Asiatech, used by the InTrack SSP bulk flow

The general `SmsService` tries active providers in order and returns after the
first successful send.

### InTrack SSP Flow

`POST /InTrackSSP/send` accepts incoming bulk SMS messages after validating the
client header. It stores messages as `InTrackMessages`.

Hangfire registers recurring job `sms-sender-job`, which:

- loads unsent InTrack messages in configured chunks
- sends them through Asiatech P2P bulk API
- updates status, try count, result code, last try time, and Asiatech reference
  ID
- respects configured retry count and loop interval

### Persistence

`NotificationDbContext` includes:

- `NotificationLogs`
- `NotificationPatterns`
- `InTrackMessages`

The service automatically runs EF migrations at startup outside development.

### Tests

Test projects found:

- `tests/Domain.Test`
- `tests/Infrastructure.Test`

Visible domain tests cover notification-pattern creation and validation rules.

## Inferred From Code

- This service likely implements the SMS notification gRPC contract consumed by
  services such as `scrat/scrat` and `neptune/subscriptions`.
- REST notification-pattern endpoints are likely backoffice/admin-facing and may
  be routed through `neptune/backofficeapigateway`.
- InTrack SSP appears to be a dedicated bulk SMS intake/delivery workflow with
  client-level shared-secret authentication.

## Needs Human Validation

- Is `neptune/notification-management` active in production?
- Is `develop` the production source branch?
- Which services consume `SmsService.SendByPattern` and `BulkSendByPattern`?
- Which admin panel owns notification-pattern management?
- Is `/InTrackSSP/send` externally reachable, internally reachable, or gateway
  protected?
- Who owns SMS provider configuration and failover order?
- Which SMS providers are currently active in production?
- Is the Hangfire dashboard exposed only internally?
- Are EF migrations intentionally run at service startup in production?
- Should standalone `appsettings.json` secret-looking values be removed and
  rotated?
- What is the official test strategy for provider failover, Hangfire delivery,
  and gRPC streaming?

## Production Risks / Sensitive Areas

- The repository contains credential-looking values in standalone
  `appsettings.json`; those values were not copied into this knowledge base and
  should be reviewed, removed, and rotated if real.
- SMS flows process MSISDN values and message content, which are sensitive user
  data.
- `/InTrackSSP/send` depends on a header secret; network exposure and rotation
  need validation.
- Hangfire dashboard exposure should be reviewed.
- Startup migrations can affect production availability if schema migration
  fails.
- Provider failover order and retries can affect SMS cost, delivery latency, and
  duplicate-send behavior.

## Suggested Knowledge Base Updates

- Treat `neptune/notification-management` as the confirmed SMS notification and
  notification-pattern service.
- Link it to `neptune/grpc-contract`, `scrat/scrat`, `neptune/subscriptions`,
  backoffice/admin workflows, SQL Server, Hangfire, Consul, Sentry, and external
  SMS providers.
- Keep provider ownership, endpoint exposure, Hangfire dashboard protection,
  production migration behavior, and secret cleanup as explicit validation
  questions.
