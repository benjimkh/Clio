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
  - "neptune-backofficeapigateway"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-backofficeapigateway.md
source_sha: 7f4a4bede2fc3fb86b092aef45593a1b8e34e266f580d6c10f999c889ba66883
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/backofficeapigateway

## Repository

- Namespace: `neptune`
- Repository: `backofficeapigateway`
- Local path: `source-repos/neptune/backofficeapigateway`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`neptune/backofficeapigateway` is a .NET 7 backoffice gateway and ACL/auth
system. It uses Ocelot to route service-prefixed backoffice APIs and also owns
backoffice login, JWT generation, route-level authorization, ACL users, roles,
resources, OTP login, password login, and request logging.

This repository appears to be the backend counterpart for Anouk's
gateway/service-prefix API model, but production ownership and exact endpoint
mapping still need human validation.

## Confirmed From Code

### Solution / Projects

The solution file is `BackOfficeApiGateway.sln`.

Projects include:

- `Gateway`
- `Authentication.Api`
- `Authentication.DataTier`
- `Authentication.RouteChecking`
- `Authentication.Abstraction`
- `Authentication.Services`
- `Authentication.Token`
- `Authentication.Redis`
- `Authentication.OtpService`
- `Authentication.ResourceSynchronizer`
- `Authentication.Tests`

### Technology Stack

- .NET 7
- ASP.NET Core
- Ocelot API gateway
- Ocelot Polly provider
- SwaggerForOcelot
- SQL Server through Entity Framework Core
- Redis through StackExchange.Redis
- JWT bearer-style custom authentication
- Consul key/value configuration helper
- RabbitMQ helper package
- Sentry logging
- xUnit and Moq for tests

### Runtime / Deployment

- GitLab CI includes shared templates from `iac/cicd`:
  - `backoffice/backoffice-build.yml`
  - `backoffice/backoffice-deploy.yml`
  - `backoffice/backoffice-dockerize.yml`
- `Gateway` Dockerfile uses FilmNet's internal .NET 7 ASP.NET runtime image.
- `Authentication.Api` Dockerfile uses FilmNet's internal .NET 7 ASP.NET runtime
  image.
- Runtime timezone is set to `Asia/Tehran`.
- Containers create and run as a non-root `app` user.
- Runtime configuration can come from local JSON in `standalone` mode, or from
  Consul key/value configs for stage, develop/kuber, and default environments.

### Gateway Behavior

Confirmed in `Gateway`:

- Uses Ocelot with Polly.
- Exposes SwaggerForOcelot UI under `docs`.
- Has a local login controller under `/login`.
- Uses a custom `DefaultAuthentication` scheme.
- Adds `ClaimsUserId` header to downstream requests from JWT claims.
- Requires the custom `Can_Proceed=OK` claim for protected Ocelot routes.
- Uses request logging middleware before routing.
- Configures a fixed-window rate limiter for the `__about` controller.

The checked-in standalone `ocelot.json` maps:

- `/video-content-service/{everything}` to an internal video content service.
- `/acl-service/{everything}` to an internal ACL service.

The production route set may be larger and stored in Consul rather than the
checked-in standalone JSON.

### Authentication / Authorization

Confirmed authentication flows:

- Generate OTP code.
- Login by OTP.
- Login by password.
- Reset password.
- `Authentication.Api` also supports change password and logout.

JWT tokens include user resources. For gateway authorization, the custom
authentication handler validates the JWT, reads resource routes/methods from the
token payload, and checks whether the current request path and HTTP method are
allowed. A wildcard/all-route resource can allow full access.

### ACL Domain

Confirmed ACL entities:

- users
- roles
- resources
- request logs

Confirmed ACL APIs:

- resource CRUD
- resource service-name listing
- role CRUD
- add/remove/list role resources
- user CRUD
- user status changes
- add/remove/list user roles
- user avatar upload/read

### Resource Synchronizer

`Authentication.ResourceSynchronizer` reads Swagger JSON URLs from
configuration and synchronizes API routes into the ACL `Resources` table. It
creates or updates resource records using route URL, HTTP method, entity/tag,
service name, and summary/description.

### Data Stores / Integrations

Confirmed dependencies by configuration/code:

- SQL Server for ACL data.
- Redis for OTP and token/session-related storage.
- Notification service integration for sending OTP messages.
- RabbitMQ helper package for request logging or related message publishing.
- Sentry for logging.
- Consul for environment configuration.
- `neptune/grpc-contract` is configured as a `Protos` git submodule.

### Tests

Test project found:

- `Authentication.Tests`

Test classes include:

- `ResourceServiceTests`
- `RoleServiceTests`
- `UserServiceTests`

## Inferred From Code / Validated By Team

- This repo backs Anouk's `VITE_API_URL` gateway, especially the
  `/acl-service` and `/video-content-service` prefixes.
- `api-v3.scratnet.com` is the production gateway hostname.
- `backoffice-gateway.fnightly.com` is not used.
- The checked-in `ocelot.json` is not the full production routing map. The full
  route map is managed in nightly Consul and production ConfigMap.
- The ACL resource synchronizer appears designed to keep route permissions in
  sync with downstream service Swagger definitions.
- `Authentication.Api` is deployed as a separate app.
- The ACL service is the source of truth for Anouk permissions. Anil has
  separate auth.

## Needs Human Validation

- Whether any legacy or hardcoded Anouk internal-IP sessions are still active.
- Is the request logging RabbitMQ path active in production?
- What is the operational process for adding a new downstream service route and
  syncing ACL resources?

## Production Risks / Sensitive Areas

- Gateway access controls protect many admin/backoffice operations.
- JWT resources are used for route-level authorization, so stale or incorrect
  resource synchronization can block valid users or allow unintended access.
- Production routing may live outside git in Consul, so code alone does not show
  the full runtime topology.
- The repository contains local configuration files with connection strings and
  secret-like values. These values must not be copied into the knowledge base;
  environment/configuration ownership should be reviewed with DevOps.
- CORS is configured broadly in `Gateway`.

## Suggested Knowledge Base Updates

- Treat `neptune/backofficeapigateway` as a confirmed .NET 7 Ocelot backoffice
  API gateway plus ACL/auth service.
- Link it to Anouk's gateway/service-prefix architecture, but keep the exact
  production hostname mapping as an open validation question.
- Add gateway route management and ACL resource synchronization to the backoffice
  operational knowledge base.
