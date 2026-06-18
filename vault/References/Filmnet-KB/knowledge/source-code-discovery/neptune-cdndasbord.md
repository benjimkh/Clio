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
  - "neptune-cdndasbord"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-cdndasbord.md
source_sha: 774680285021c5b0c56e2e879cbf6fb5132532949ce9e145b16cbc7715b63fb1
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/cdndasbord

## Repository

- Namespace: `neptune`
- Repository: `cdndasbord`
- Local path: `source-repos/neptune/cdndasbord`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`neptune/cdndasbord` is a .NET 9 CDN dashboard/API repository. It appears to be
an admin-facing tool for managing CDN Manager data such as edges, CDN data
centers, use-case types, origin servers, server groups, and transcode profiles.

The repository includes an ASP.NET Core API, a Blazor WebAssembly frontend, JWT
authentication with ASP.NET Identity, EF Core persistence, and Docker packaging.
The most complete active workflow found is edge management. Several other
controller/service areas exist but their service implementations currently throw
`NotImplementedException`.

## Confirmed From Code

### Technology Stack

- .NET 9.
- ASP.NET Core Web API.
- Blazor WebAssembly frontend.
- ASP.NET Core Identity.
- JWT bearer authentication.
- Entity Framework Core with SQL Server.
- Swagger/OpenAPI.
- MudBlazor in the frontend.

### Runtime / Deployment

- Solution file: `CDNDasbord.sln`.
- API project: `Src/Presentation/CDN.Dasbord.Api/CDN.Dasbord.Api.csproj`.
- Web project exists under `Src/Presentation/CDN.Dasbord.Web`.
- Dockerfile: `Src/Presentation/CDN.Dasbord.Api/ci/Dockerfile`.
- Docker runtime image is an internal FilmNet/Scrat .NET ASP.NET 9 image.
- Container timezone is set to `Asia/Tehran`.
- Container runs as a non-root `app` user.
- Default API HTTP URL in config is `http://0.0.0.0:5218`.

### Configuration

Important configuration keys found:

- `ConnectionStrings:DefaultConnection`
- `ConnectionStrings:IdentityConnection`
- `Jwt:Issuer`
- `Jwt:Audience`
- `Jwt:Key`
- `Jwt:TokenExpirationMinutes`
- `Kestrel:Endpoints:Http:Url`

No secret values are documented here.

### API Surface

Confirmed controllers:

- `AuthController`
- `EdgesController`
- `CdnDataCentersController`
- `UseCaseTypesController`
- `OriginServersController`
- `ServerGroupsController`
- `ServerGroupOriginServersController`
- `TranscodeProfilesController`
- `TranscodeProfileDetailsController`

Authentication endpoints:

- `POST /api/Auth/login`
- `POST /api/Auth/register`
- `POST /api/Auth/refresh`
- `POST /api/Auth/logout`

Edge endpoints:

- `POST /api/Edges/GetAllByFilters`
- `POST /api/Edges`
- `POST /api/Edges/BatchCreate`
- `PUT /api/Edges/Update/{id}`
- `PUT /api/Edges/ChangeStatus/{id}`
- `PUT /api/Edges/ChangeEdgeTypes/{edgeType}`
- `PUT /api/Edges/ChangeStatusBySelectItem/{isActive}`
- `PUT /api/Edges/DeleteBySelectItem/{isDelete}`
- `DELETE /api/Edges/{id}`

`EdgesController`, `CdnDataCentersController`, and `UseCaseTypesController` are
explicitly restricted to the `Admin` role. Other controllers need authorization
validation because not all have visible controller-level authorization
attributes.

### Domain / Data Model

The main CDN DbContext includes:

- `OriginServers`
- `Edges`
- `ServerGroups`
- `ServerGroupOriginServers`
- `TranscodeProfiles`
- `TranscodeProfileDetails`
- `UseCaseType`
- `CdnDataCenters`

The identity DbContext includes:

- `Users`
- `UserTokens`
- ASP.NET Identity roles, with an `Admin` role seeded in migrations.

Edge fields include:

- name
- data center
- active/healthy flags
- health-check URL
- stats URL
- domain/domain2
- edge type
- internet price
- use case
- bandwidth
- MP4/download domains
- parent/child edge relationship

### Edge Management Behavior

Confirmed edge operations include:

- creating one edge
- batch-creating edge parents and children from name/domain patterns
- filtering parent edges and nested children
- toggling active status for a parent and children
- changing edge type for selected parents and children
- soft-deleting/restoring selected parents and children
- updating edge metadata

Health-check and stats URLs are generated from edge domains in code.

### Authentication Behavior

The API uses ASP.NET Identity users/roles and JWT bearer authentication.
Generated access and refresh tokens are hashed before storage in `UserTokens`.
JWT validation checks both JWT signature/lifetime and token presence/validity in
the database.

### Frontend

The Blazor WebAssembly frontend:

- uses MudBlazor
- configures auth state and local storage
- uses JWT authorization message handler
- points API clients at `http://localhost:5218/` in the inspected source
- includes services for auth, edge, use-case type, and CDN data center APIs

### Incomplete / Generated Areas

Several application service classes are present but currently throw
`NotImplementedException`, including:

- origin server service
- server group service
- server group origin server service
- transcode profile service
- transcode profile detail service

The repository also contains committed `bin/` and `obj/` build artifacts.

### Tests

No test project was found in the inspected repository tree.

## Inferred From Code

- This repository is likely an admin/operations dashboard for CDN data managed
  in or around `Neptune_CdnManager`.
- It may be newer or experimental because it targets .NET 9 and has incomplete
  service implementations.
- It appears separate from `neptune/cdn-manager`, which is the production CDN
  backend service scanned earlier.
- Edge management is the most complete feature area in the inspected code.

## Needs Human Validation

- Is `neptune/cdndasbord` active in production, staging, or still experimental?
- Is the repository name intentionally spelled `cdndasbord`?
- Is `develop` the production source branch?
- Which team uses this dashboard?
- Does this replace or supplement Anouk CDN-manager screens?
- Which endpoints are actually reachable in production?
- Should all non-auth controllers require `Admin` authorization?
- Are the origin/server-group/transcode-profile controllers intentionally
  exposed while their services are not implemented?
- Should committed `bin/` and `obj/` artifacts be removed from the repository?
- Should standalone `appsettings.json` credential-looking values and JWT key be
  removed and rotated?
- Is the Identity database separate from the CDN Manager database by design?
- What automated test strategy should cover edge-management and auth flows?

## Production Risks / Sensitive Areas

- The repository contains credential-looking values and a JWT key in standalone
  `appsettings.json`; those values were not copied into this knowledge base and
  should be reviewed, removed, and rotated if real.
- Edge management can directly affect CDN routing/availability.
- Some controller surfaces appear to call service methods that currently throw
  `NotImplementedException`.
- Not all controllers visibly require authorization.
- API clients in the Blazor frontend point to localhost in the inspected source.
- Committed build artifacts increase repository size and may carry stale
  compiled/config outputs.
- No tests were found.

## Suggested Knowledge Base Updates

- Treat `neptune/cdndasbord` as a CDN operations/admin dashboard candidate, not
  as the core CDN management backend.
- Link it to `neptune/cdn-manager`, CDN edge operations, Anouk/backoffice
  migration questions, and Infra/CDN ownership.
- Keep production status, endpoint authorization, incomplete service areas,
  identity/database boundaries, build-artifact cleanup, and secret cleanup as
  explicit validation questions.
