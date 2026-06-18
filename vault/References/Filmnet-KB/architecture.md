---
tags:
  - filmnet
  - general
  - filmnet-kb
categories:
  - teams
  - general
  - filmnet-kb
aliases:
  - "architecture"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: architecture.md
source_sha: 91a2f533bb78b3e67df0805330b2fd51f40f944682c42c4d834750a4f0fb8f32
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Architecture Knowledge Base

> Purpose:
This document describes FilmNet technical architecture at a product/system level.
It is used to understand system boundaries, ownership, and feature impact.

---

# 1. System Overview

## Business Type
- OTT / VOD streaming platform

## Core System Goals
- high availability
- low playback startup latency
- scalable content delivery
- secure content access
- operational stability
- payment gateway availability

## Architecture Style
- [ ] monolith
- [ ] modular monolith
- [ ] microservices
- [ ] hybrid
- [ ] unknown

Notes:
...

---

# 2. Major Domains

## Consumer Product Domain
Known:
- Web application
- Camila website
- Carla TV website
- Android mobile/tablet app
- Android TV app
- iOS app
- Movie playback
- Series playback
- User profile
- Watch history
- Subscription

Unknown:
- wishlist / favorites
- notification support outside Android
- parental control
- offline download support outside Android
- continue watching ownership

Notes:
...

---

## Content Management Domain
Known:
- content publishing workflows
- metadata management

Unknown:
- ingestion pipeline
- subtitle workflow
- dubbing workflow
- trailer workflow
- approval workflow

Notes:
...

---

## Delivery / Streaming Domain
Known:
- CDN delivery architecture
- HLS delivery
- MP4 delivery
- JWT protected delivery
- edge caching
- shield caching
- origin delivery

Notes:
- delivery URLs include JWT authorization
- HLS generated via nginx-vod/kaltura stack

Unknown:
- DRM stack
- live streaming production readiness
- packager ownership

---

## Monetization Domain
Known:
- subscription model exists

Unknown:
- payment gateways
- invoice service
- renewal logic
- promo code system
- refund handling
- entitlement ownership

Notes:
...

---

## Analytics Domain
Unknown:
- playback analytics
- BI pipelines
- product analytics
- experimentation

Notes:
...

---

# 3. Client Applications

## Web
Known:
- browser playback
- video.js
- Camila is the full FilmNet website
- Camila URL: https://filmnet.ir
- Camila is optimized for laptop/computer views
- Camila has full search
- Carla is a simpler TV-oriented website
- Carla supports simple search
- Carla only plays MP4

Unknown:
- frontend framework
- SSR/CSR architecture
- admin frontend stack
- whether Camila serves mobile browser traffic
- whether Camila and Carla share APIs or codebase
- exact supported TV browsers/devices for Carla

Owner Team:
Frontend Team

---

## Mobile
Known:
- Android app exists for mobile and tablet
- Android app supports offline viewing
- Android app supports notifications
- Android app supports in-app update
- iOS app exists as a legacy codebase
- iOS app is being rewritten with KMP
- new KMP-based iOS rewrite is near finish

Unknown:
- exact Android minimum version
- Android offline storage/DRM model
- Android push notification provider
- Android in-app update mechanism
- exact KMP architecture for iOS
- iOS migration plan from legacy codebase
- feature parity between Android, iOS, and web

Owner Team:
Mobile Team

---

## TV
Known:
- TV experience exists
- Carla is a simple TV-oriented website
- Android TV app exists
- Android TV app is installed on TV or Android box devices

Unknown:
- exact Android TV device/vendor support
- Android TV playback formats
- LG
- Samsung
- Apple TV
- other smart TV platforms
- whether Carla and Android TV app share APIs or playback behavior

Owner Team:
Mobile Team / Frontend Team depending on client

---

## Android Markets
Known:
- Cafe Bazaar
- Myket
- Netbox
- Homa

Unknown:
- release process per market
- market-specific feature flags or restrictions
- ownership of market submissions

---

## Admin Panels
Unknown:
- content admin
- campaign admin
- subscription admin
- reporting admin
- support admin

Owner Team:
...

---

# 4. Backend Services

For EACH service fill this template:

## Service Template

### Service Name
...

### Responsibility
...

### API Type
- REST
- GraphQL
- gRPC
- internal only
- unknown

### Dependencies
- database
- redis
- messaging
- external APIs
- other services

### Owned By
...

### Criticality
- low
- medium
- high
- critical

### Feature Impact Examples
...

---

# 5. Streaming Delivery Architecture

## Player Layer
Known:
- video.js

Unknown:
- DRM integration
- subtitle rendering ownership
- ad insertion

---

## Edge Layer
Known:
- nginx
- SSD caching
- edge delivery nodes

Unknown:
- routing ownership
- invalidation workflows

---

## Shield Layer
Known:
- Apache Traffic Server

Unknown:
- cache policy ownership
- request collapsing policies

---

# 6. Admin Panels

## Known Panels

### Anouk
Known:
- newer admin panel
- video file manager
- video transcode workflow setup
- subtitle and audio attachment
- subscriptions
- discount codes
- voucher codes
- subscription packages
- online cinema tickets
- customers
- VAST
- campaigns
- user management

Unknown:
- exact RBAC/permission model
- owning team
- API/backend ownership
- overlap with Anil user management
- campaign and VAST integration details

### Anil
Known:
- older admin panel
- categories management
- countries, genres, categories
- cast management
- images
- video contents
- website widgets such as sliders and banners
- user management
- cities
- customer comments
- tag manager
- final file linkage for video content rows

Unknown:
- exact RBAC/permission model
- owning team
- API/backend ownership
- whether Anil is actively developed or mainly legacy-maintained
- whether website widgets affect only web or also mobile/TV

---

# 7. Content Publishing Workflow

Known:
- content team creates video content metadata in Anil
- content team uploads master MP4 to the transcoder server via FTP
- content team creates the video file record in Anouk
- audio tracks and subtitles are attached before transcoding
- transcoder exports 480p, 720p, 1080p, and 2K outputs
- content team links the transcoded file back to the video content row in Anil

Risks:
- workflow crosses Anil, FTP/transcoder, Anouk, and Anil again
- manual linkage can cause wrong file attachment
- transcoder or FTP issues can block publishing
- missing audio/subtitle setup can cause rework

Unknown:
- transcoder job lifecycle ownership
- storage location for master/transcoded outputs
- QC/approval step timing
- failure retry process
- staging/preview availability

---

# 8. Open Questions

Track detailed open questions in `knowledge/questions/open-questions.md`.

## Origin Layer
Known:
- nginx
- nginx-vod
- kaltura module
- SAN/object storage

Unknown:
- replication strategy
- backup strategy

---

# 6. Security Architecture

Known:
- JWT authorization in content paths

Unknown:
- auth provider
- session management
- admin RBAC
- API gateway auth
- DRM

---

# 7. Data Layer

Unknown:
- primary databases
- ownership map
- schema domains
- caching layers
- search engine
- queue systems

---

# 8. Infrastructure / Deployment

Unknown:
- cloud vs on-prem
- Kubernetes
- docker usage
- CI/CD
- release pipelines
- observability stack

Known:
- production delivery infrastructure exists

---

# 9. Integrations

List external systems:

- payment providers
- SMS providers
- email providers
- analytics
- BI
- CRM
- support systems
- CDN partners
- auth providers

---

# 10. Feature Impact Checklist

For every feature ask:

[ ] web affected?
[ ] mobile affected?
[ ] TV affected?
[ ] admin affected?
[ ] backend API affected?
[ ] DB affected?
[ ] analytics affected?
[ ] subscription affected?
[ ] auth affected?
[ ] CDN affected?
[ ] streaming affected?
[ ] cache invalidation needed?
[ ] rollout risk?
[ ] rollback plan?

---

# 11. Known Risks

Known:
- playback latency is critical
- cache efficiency impacts business
- outages are high impact

Unknown:
...

---

# 12. Open Questions For Team

Questions to collect:

- list all backend services
- list all admin panels
- ownership matrix
- payment architecture
- auth architecture
- analytics architecture
- deployment model
- release flow
