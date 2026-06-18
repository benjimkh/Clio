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
  - "neptune-ga4worker"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-ga4worker.md
source_sha: 8f143d386c74679da02f394c44b71caa1e585d5ac10416c2c833fe3bf6ab27a7
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/ga4worker

## Repository

- Namespace: `neptune`
- Repository: `ga4worker`
- Local path: `source-repos/neptune/ga4worker`
- Branch inspected: `main`
- Inspection mode: read-only source scan

## Summary

`neptune/ga4worker` is a very small .NET 9 project containing a GA4 Measurement
Protocol service helper. The helper can post event payloads to
`https://www.google-analytics.com/mp/collect` using configured measurement IDs
and API secrets for multiple FilmNet platform buckets.

The inspected `Program.cs` only builds and runs an empty ASP.NET Core web
application. No controller, hosted worker, endpoint, background service, queue
consumer, or dependency-injection registration for `Ga4Service` was found.
Because of that, this repository should be treated as a GA4 integration stub or
unfinished worker until production usage is validated.

## Confirmed From Code

### Technology Stack

- .NET 9.
- ASP.NET Core Web SDK.
- `HttpClient` and `PostAsJsonAsync` for outbound GA4 calls.
- System.Text.Json serialization attributes for GA4 payload models.

### Runtime / Deployment

- Solution file: `GA4.sln`.
- Project file: `GA4.Worker/GA4.Worker.csproj`.
- No Dockerfile found.
- No CI/deployment file found in the inspected tree.
- `Program.cs` only creates and runs a default web application.

### Configuration

Important configuration keys found:

- `GA4:Secrets_API:MeasurementId`
- `GA4:Secrets_API:ApiSecret`
- `GA4:Andorid_TV:MeasurementId`
- `GA4:Andorid_TV:ApiSecret`
- `GA4:Andorid_Mobile:MeasurementId`
- `GA4:Andorid_Mobile:ApiSecret`

No secret values are documented here.

Note: the platform names are spelled as they appear in code, including
`Andorid_TV` and `Andorid_Mobile`.

### GA4 Event Flow

`Ga4Service.SendEventAsync` accepts:

- client ID
- event name
- event parameters
- platform enum

It builds a Measurement Protocol request body with:

- `client_id`
- `events`
- event `name`
- event `params`

It selects measurement ID and API secret by platform, posts the body to GA4, and
calls `EnsureSuccessStatusCode`.

### Platform Enum

Configured platform enum values:

- `Secrets_API`
- `Andorid_TV`
- `Andorid_Mobile`

### Tests

No test project was found.

## Inferred From Code

- This is likely intended to send backend/server-side analytics events to GA4.
- It may be intended for API, Android TV, and Android Mobile event streams.
- The repository does not currently prove an active worker/runtime integration.

## Needs Human Validation

- Is `neptune/ga4worker` active in production?
- What system calls or hosts `Ga4Service`?
- Is this intended to be a background worker, HTTP service, queue consumer, or
  library?
- Which FilmNet events should be sent to GA4 from backend systems?
- Are the `Andorid_*` configuration names intentionally misspelled, or should
  they be corrected with migration compatibility?
- Where are GA4 Measurement Protocol secrets managed in production?
- Should secrets in `appsettings.json` be removed and rotated?
- What retry, batching, rate-limit, and dead-letter behavior is required for GA4
  event delivery?
- What automated tests should validate event payload shape and platform routing?

## Production Risks / Sensitive Areas

- The repository contains GA4 API secret-looking values in `appsettings.json`;
  those values were not copied into this knowledge base and should be reviewed,
  removed, and rotated if real.
- No active worker loop, endpoint, queue consumer, or DI registration was found.
- No retry/backoff behavior is visible around GA4 calls.
- No tests were found.
- The platform enum/config spelling may create compatibility or operational
  confusion.

## Suggested Knowledge Base Updates

- Treat `neptune/ga4worker` as a GA4 Measurement Protocol helper/stub until a
  production runtime path is confirmed.
- Link it to analytics/BI ownership and client/backend event instrumentation
  questions.
- Keep production activation, event ownership, secret handling, retry semantics,
  and payload testing as explicit validation questions.
