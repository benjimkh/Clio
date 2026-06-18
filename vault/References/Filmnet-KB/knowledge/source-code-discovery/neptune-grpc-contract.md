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
  - "neptune-grpc-contract"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-grpc-contract.md
source_sha: c71fed5c1d01034ea4caa1132fa12fa73c1c089a061cb79420db9b76b5073091
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/grpc-contract

## Repository

- Namespace: `neptune`
- Repository: `grpc-contract`
- Local path: `source-repos/neptune/grpc-contract`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`neptune/grpc-contract` is a shared protobuf contract repository for FilmNet /
Neptune service-to-service APIs. It contains proto definitions for CDN playback
URL generation, CDN edge URL rewriting, subscriptions, cinema online tickets,
payments, VAST ads, notification SMS, user activity, watch stats, customer
management, video-content/catalog APIs, widgets, survey, code-check, and media
file analysis.

This repository does not by itself prove which production service currently
implements each contract. It is a contract source of truth and should be linked
to implementation repositories as each service is scanned.

## Confirmed From Code

### Repository Shape

- Proto-only repository.
- No application runtime, Dockerfile, or test suite found in the inspected tree.
- Contains 28 `.proto` files and about 3,025 lines of proto definitions.
- Uses `proto3`.
- Most contracts define C# namespaces, which matches the .NET services already
  found in the FilmNet backend ecosystem.

### Contract Domains

Confirmed proto areas:

- `cdn-manager`
- `subscriptions`
- `vast`
- `notifications`
- `payment`
- `video-contents`
- `widgets`
- `user-activity`
- `customers`
- `watch-stat`
- `survey`
- `media-file-analyzer`
- `code-check`
- shared `contract`
- `__About`

### CDN Manager Contracts

`cdn-manager/CdnManager.proto` defines `CdnManagerService` with methods for:

- video-file lookup
- video-file list lookup
- signed playback URL generation
- free-access playback URL generation
- MP4 URL generation
- free-access MP4 URL generation

The request/response models include:

- user IP
- user ID
- user token key
- internet rate
- video-file unique ID
- owner reference ID
- cinema online flag
- expiration ticks
- specific use case
- subtitles
- opening/closing credits
- playback duration
- video-file status lifecycle

`cdn-manager/edge-manager.proto` defines `EdgeManager` with URL rewrite methods
for playback and VAST URLs.

### Subscription / Cinema Contracts

`subscriptions/Subscriptions.proto` defines subscription-plan, discount/voucher,
subscription creation, in-app purchase, third-party subscription, active
subscription, and subscription history methods.

`subscriptions/CinemaOnline.proto` defines cinema online ticket status, invoice,
ticket creation, in-app ticket purchase, ticket lookup, and transaction lookup
methods.

`subscriptions/SubscriptionContract.proto` defines shared ticket and discount
enums.

### Payment Contracts

`payment/PaymentGrpc.proto` defines payment gateway lookup, payment request,
payment transaction, store purchase registration, remaining subscription, and
temporary token purchase methods.

### VAST / Advertising Contracts

`vast/vast.proto` defines `VastService.GetVastJson`.

The request model includes:

- tags
- content ID
- VAST type
- related content IDs
- continue-watch/current-runtime values
- exception MSISDN/IP fields
- ISP
- plan
- specific use case
- internet rate
- platform

### Notification Contracts

`notifications/SmsNotifications.proto` defines `SmsService` with:

- single pattern-based SMS send
- streaming bulk pattern-based SMS send

### User Activity Contracts

`user-activity` defines separate services for:

- content rating
- content bookmarks
- content comments

Confirmed operations include rating set/get, series rating lookup, bookmark
create/delete/list/existence, comment create/list, like, dislike, and undo.

### Customer / Device Contracts

`customers/Customer.proto` defines customer and device operations:

- customer existence lookup
- get customer by MSISDN or ID
- get-or-add customer/device
- get device by ID or unique identifier
- get tracking info
- update customer profile/avatar
- update device push token
- get application version/update metadata

### Watch Stat Contracts

`watch-stat/WatchStat.proto` defines watch profile operations:

- get/set user-content watch position
- get watch list
- get continue-watch list
- set continue-watch flag

### Video Content / Catalog Contracts

`video-contents` defines catalog contracts for:

- video content list/get
- list by IDs
- compact list by IDs
- season/episode/series/bundle lookups
- add video-content visit
- cast list
- client-oriented cards/full models for movies, bundles, series, seasons,
  episodes, and casts
- supporting entities: awards, cast, categories, countries, galleries, genres,
  tags

Shared catalog models include content status, content type, language, age/rating,
images, year calendar, sort direction, and SEO metadata.

### Widget / Survey / Analyzer / Code-Check Contracts

- `widgets/Widget.proto` defines home/widget list contracts with widget item
  types and navigation configurations.
- `survey/Survey.proto` defines survey group lookup, survey lookup, and vote
  contracts.
- `media-file-analyzer/Analyzer.proto` defines media analysis for video, audio,
  and subtitle metadata.
- `code-check/code-check.proto` defines code policy and subscription lookup
  contracts.

### Shared Contract Models

`contract/NeptuneContract.proto` defines shared tracking and UTM metadata.

## Inferred From Code

- This repository is a shared dependency used by multiple services and client
  generators rather than a deployable service.
- It is likely the canonical gRPC schema source for .NET Neptune services and
  some Go services that implement or consume these APIs.
- `scrat/scrat` uses this repository as a proto submodule under `Protos`.
- The contract set confirms that FilmNet has internal gRPC boundaries for
  playback URL generation, subscriptions/tickets, payments, ads, notifications,
  user activity, watch history, customer/device management, catalog/widgets,
  surveys, and media analysis.

## Needs Human Validation

- Is `develop` the canonical branch for consumers, or should production use a
  tagged/released branch?
- Which repositories generate code directly from this repo?
- Which services currently implement each proto service?
- Which services consume each proto service?
- What is the release/versioning policy for backward-compatible and breaking
  contract changes?
- Are generated client/server artifacts committed elsewhere or generated in CI?
- Are stale contracts still present for retired services?
- Is there a central ownership process for approving proto changes?
- Should enum/value naming be normalized before new services depend on these
  contracts?

## Production Risks / Sensitive Areas

- Contract changes can break multiple services if versioning and rollout order
  are not controlled.
- Several contracts include user identifiers, MSISDN, IP address, device IDs,
  push tokens, purchase tokens, and tracking data; contract consumers must treat
  these as sensitive personal or transactional data.
- The repository does not visibly include compatibility tests or generated-code
  validation.
- Some contracts mix older Filmnet namespaces with newer Neptune namespaces,
  which may reflect migration history and should be understood before broad
  refactors.

## Suggested Knowledge Base Updates

- Treat `neptune/grpc-contract` as the shared gRPC/protobuf contract repository.
- Link implementation repos to these contracts during future scans.
- Add explicit ownership and versioning questions before automating contract
  updates or code generation.
