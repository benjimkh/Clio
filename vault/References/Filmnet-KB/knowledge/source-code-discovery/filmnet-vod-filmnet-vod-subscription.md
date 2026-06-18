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
  - "filmnet-vod-filmnet-vod-subscription"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-filmnet-vod-subscription.md
source_sha: 2c6d26beb4de7b2961530d3b8e6b53e2ca530aa514e5cbad7c409db850aebb8e
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/filmnet.vod.subscription

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/filmnet.vod.subscription`
- Local path: `source-repos/filmnet-vod/filmnet.vod.subscription`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15
- Source branch rechecked: `prod`

## High-Level Classification

`filmnet.vod.subscription` is a .NET subscription facade/API. It manages
client registration and JWT/refresh-token authentication locally, while
delegating subscription package listing, subscription checks, and third-party
subscription creation to the Neptune subscription gRPC service.

This repo should not be treated as the primary subscription data source without
team validation.

## Technology

- C# / ASP.NET Core
- REST API with API versioning
- JWT bearer authentication
- MediatR command/query handlers
- EF Core / SQL Server for local client and token storage
- gRPC client generated from Neptune subscription protobuf contracts
- Consul configuration helper
- Sentry logging
- Dockerfile for API deployment

## Confirmed Responsibilities From Code

- Register API clients through an admin-only endpoint.
- Issue access and refresh tokens for client credentials.
- Refresh access tokens.
- Validate JWT and extract client ID for subscription creation.
- List subscription packages from the Neptune subscription gRPC service.
- Check whether an MSISDN has an active subscription.
- Create a subscription for an MSISDN with subscription plan, transaction ID,
  and client ID.
- Normalize/validate MSISDN values before gRPC calls.

## API Surface

Observed REST routes:

- `POST /api/v{version}/Account/Register`
  - admin-only client registration
- `POST /api/v{version}/Account`
  - client credential login, returns access/refresh tokens
- `POST /api/v{version}/Account/{refreshToken}`
  - refresh token flow
- `GET /api/v{version}/subscription/packages`
  - returns subscription packages
- `GET /api/v{version}/subscription/{msisdn}`
  - checks subscription state
- `POST /api/v{version}/subscription`
  - creates subscription from request body
- `POST /api/v{version}/subscription/{msisdn}`
  - creates subscription from route/body/query parameters
- `GET /api/v2/subscription/{msisdn}/{packageId}`
  - checks subscription state and package eligibility for a specific package
- `GET /__about/*`
  - diagnostic endpoints

## Local Data Model

Local EF context stores:

- `ClientEntity`
- `ClientTokenEntity`

Observed client/token concepts:

- client name
- password hash and salt
- access token hash
- refresh token hash
- token expiration
- refresh token expiration

## External Dependencies

Confirmed:

- Neptune subscription gRPC service:
  - `GetSubscriptionPlans`
  - `GetSubscriptions`
  - `CreateSubscriptionWithThirdParty`
- SQL Server for local API client/token database.
- Consul or mounted JSON config for environment configuration.

## Configuration / Deployment

Observed configuration flow:

- `DEPLOY_ENV=standalone`: reads `appsettings.json`.
- debug builds use `ConsulConfigurations-Local.json`.
- `DEPLOY_ENV=stage`: reads stage Consul config.
- `DEPLOY_ENV=kuber`: reads develop Consul config.
- `DEPLOY_ENV=kuber-prod`: reads `config/appsettings.json`.
- default non-debug mode reads `ConsulConfigurations.json`.

Important config keys by name only:

- `Url:Ip`
- `Url:RestPort`
- `SetupSwaggerApiDocumentation`
- JWT bearer settings
- SQL Server connection for local subscription facade database
- Neptune subscription gRPC base address/client settings
- optional `XApiKey` middleware setting if enabled
- Sentry logging settings

## Relationship To Other Systems

Confirmed:

- This service is a REST/JWT facade over the Neptune subscription gRPC service.
- It creates third-party subscriptions using `PaymentGateway.ThirdParty`.
- It filters/package-adapts subscription plans received from Neptune gRPC.
- The `prod` branch includes both V1 and V2 controller paths. V1 endpoints are
  mostly hidden from Swagger through `ApiExplorerSettings(IgnoreApi = true)`;
  V2 is the documented public surface.

Needs validation:

- Whether this service is still active in production.
- Which third-party integrations or clients consume it.
- Whether `filmnet-vod/payment`, `neptune/subscriptions`, or another service is
  the canonical integration point today.

## Production Risk Notes

- This service can create subscriptions, so it is entitlement-critical.
- Client credential and refresh-token handling must be reviewed before adding
  new external clients.
- Source includes credential/config-looking values; values were not copied into
  this knowledge base.
- There is an `ApiKeyMiddleware` implementation, but it was not observed in the
  active `Program.cs` pipeline on the `prod` branch.
- A small validation bug appears possible in `AccountsController`: the second
  blank check appears to check `clientId` again instead of `clientSecret` in
  both V1 and V2 controllers.
- The V2 create-subscription path uses a `ValidatePrice` filter before creating
  a subscription; price/package validation behavior should be validated with
  the subscription/payment owners.

## Needs Validation

- Active production status and route/base URL.
- Current consumers and approved client list.
- Whether the local client/token database is actively used.
- Exact auth model: JWT only, API key middleware, or both.
- Relationship with payment-created subscriptions and direct third-party
  subscription creation.
- Operational owner and release process.
- Test coverage for token issuance, refresh, package listing, subscription
  check, and create-subscription flows.
