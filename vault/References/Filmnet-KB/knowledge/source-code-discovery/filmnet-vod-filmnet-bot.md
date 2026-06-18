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
  - "filmnet-vod-filmnet-bot"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-filmnet-bot.md
source_sha: bc2af62f9a3a80da8fa97192b63d37f0f41ff5c12929d0bc3d1bde3425a0b842
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/filmnet-bot

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/filmnet-bot`
- Local path: `source-repos/filmnet-vod/filmnet-bot`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`filmnet-bot` is a small .NET 7 web/worker service for a FilmNet Bale bot.

It runs a hosted bot polling loop, stores bot users in SQL Server, requests the
user's contact/MSISDN, and then sends a Bale WebApp button that opens FilmNet
with a generated query-token value.

## Technology

- C# / .NET 7
- ASP.NET Core controllers
- Hosted background service
- Entity Framework Core SQL Server
- `Telegram.Bot` client configured against Bale API base URL
- Consul configuration helper
- Dockerfile for Linux container deployment

## Confirmed Responsibilities From Code

- Starts a Bale bot when `ApplicationSetting:BaleBotEnabled` is true and
  `ApplicationSetting:BaleBotToken` is configured.
- Uses Telegram.Bot long polling with Bale endpoint `https://tapi.bale.ai`.
- Handles `/start` messages.
- If the bot already knows the user's phone number, it sends a FilmNet web-app
  button immediately.
- If the bot does not know the phone number, it requests contact sharing through
  a reply keyboard.
- Stores or updates bot-user mapping:
  - internal `Id`
  - Bale/Telegram user ID
  - MSISDN
  - bot type
  - soft-delete/status columns
  - row-version and sequence fields
- Builds a web-app URL by appending the internal bot-user ID as a `token` query
  parameter.
- Exposes `__about` diagnostic endpoints for version/info/test exception,
  protected by a configurable rate limiter except for version.

## Data Model

Entity: `BotUser`

- `Id`: GUID primary key
- `SeqId`: clustered unique sequence
- `Version`: SQL row-version
- `CreatedAt`, `ModifiedAt`, `DeletedAt`
- `IsDeleted`
- `BotUserId`: Bale/Telegram user ID
- `Msisdn`
- `Type`: currently `Bale = 0`

The EF model has:

- soft-delete query filter on `IsDeleted`
- index on `Msisdn`
- clustered unique index on `SeqId`

## APIs

### Bot / Bale

- Long-polling bot interaction through Bale-compatible Telegram API.
- Main command handled: `/start`.
- Contact sharing is used to capture MSISDN.

### HTTP Diagnostics

- `GET /__about/version`
- `GET /__about/info/{versionString}`
- `GET /__about/exception/{versionString}`

These appear operational/diagnostic rather than product APIs.

## Configuration

Observed configuration loading:

- `DEPLOY_ENV=standalone`: reads `appsettings.json`.
- debug builds use `ConsulConfigurations-Local.json`.
- `DEPLOY_ENV=kuber`: reads `ConsulConfigurations-Develop.json`.
- `DEPLOY_ENV=kuber-prod`: reads `config/appsettings.json`.
- default non-debug mode reads `ConsulConfigurations.json`.
- environment variables are also added.

Important config keys by name only:

- `ConnectionStrings:DefaultConnection`
- `ApplicationSetting:BaleBotEnabled`
- `ApplicationSetting:BaleBotToken`
- `ApplicationSetting:WebAppUrl`
- `ApplicationSetting:WebAppImageUrl`
- `AboutControllerRateLimiter:Enabled`
- `AboutControllerRateLimiter:PermitLimit`
- `AboutControllerRateLimiter:WindowSeconds`
- `Kestrel:*`

## Deployment

- Dockerfile uses internal FilmNet/Scrat .NET 7 ASP.NET runtime image.
- Published app is expected under `publish/`.
- Container timezone is set to `Asia/Tehran`.
- Container runs as a non-root generated user.

## Production Risk Notes

- Source includes credential-looking SQL connection strings and a bot token in
  local appsettings. Values were not copied into this knowledge base.
- The web-app URL token is the database GUID of `BotUser`; validation and
  expiry behavior need review in the consuming web app/backend.
- The bot parses contact phone number into `long`; input normalization and
  country-prefix behavior should be validated.
- The hosted service uses long polling; horizontal scaling behavior should be
  validated before running multiple replicas.

## Inferred Role

- Likely a Bale entrypoint/acquisition or lightweight customer-login flow into
  a FilmNet web experience.
- The service is production-adjacent because it stores MSISDN mappings and
  opens user-facing FilmNet web-app sessions.

## Needs Validation

- Whether this bot is active in production.
- Which product/business workflow owns the Bale bot.
- Which web application consumes `ApplicationSetting:WebAppUrl`.
- How the `token` query parameter is authenticated, authorized, expired, or
  exchanged downstream.
- Whether one bot replica is required because of long polling.
- Official secret cleanup/rotation status for checked-in token/connection
  values.
- Owner/team and release process.
