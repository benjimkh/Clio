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
  - "admin-panels"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/systems/admin-panels.md
source_sha: 9799e5424514725f8d33ee0c00cc1b5aa42aef41b47836d423df61e3201a2745
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Admin Panels

## Summary

FilmNet currently has multiple known admin/backoffice surfaces:

- Anouk: newer panel
- Anil: older panel
- `filmnet-v2/filmnet-admin-panel`: new Next.js admin frontend being written as
  the target replacement for both Anil and Anouk
- `filmnet-vod/admin-panel`: under development
- `filmnet-vod/iplocator-panel`: under development

Some operational workflows are split across both panels, especially content
publishing.

Target direction:

- FilmNet is moving toward one unified admin panel instead of maintaining Anil
  and Anouk as separate long-term admin surfaces.
- The backend for the new admin panel is owned by Mohammad Allah Verdi
  ("Mohammad CDN").
- This is being built fresh from zero rather than as a direct migration from
  Anil to Anouk.
- Existing workflows remain temporarily in Anil or Anouk during migration.

## Anouk

URL: `https://admin-v3.scratnet.com`

Known source repository:

- `neptune/anouk`

Source-code discovery:

- `knowledge/source-code-discovery/neptune-anouk.md`

Known role:

- newer admin panel
- current/transition admin surface while the new unified admin panel is being
  built
- React/TypeScript/Vite admin frontend
- static frontend served by nginx
- gateway/service-prefix based backoffice client
- backed by `neptune/backofficeapigateway` at `https://api-v3.scratnet.com`
  for gateway and ACL/auth routes
- video file operations
- subscriptions
- campaigns
- VAST
- customers
- user management
- ACL users, roles, and resources
- customer reports and histograms
- watch stats reports
- widgets including home and Android channel widgets
- MIS/SSRS reports

Known capabilities:

- create video file records
- attach audio tracks
- attach subtitles
- trigger or prepare video transcode workflow
- manage discount codes
- manage voucher codes
- manage subscription packages
- manage online cinema tickets
- manage subscription plan groups
- manage ticket discounts and ticket vouchers
- manage VAST advertisements, campaigns, and MSISDN exceptions
- view VAST impression reports
- manage video content taxonomy: categories, genres, tags, casts, awards,
  countries
- view customer details, devices, subscriptions, online cinema, and tracking
  information
- view watched-content traffic, watch time, and user reports

Related backend findings:

- `neptune/subscriptions` owns Anouk's subscription, voucher, discount,
  subscription plan, cinema online ticket, ticket discount, and ticket voucher
  backend domains.
- `neptune/backofficeapigateway` routes `/subscription-service` traffic to the
  subscription internal API through Ocelot.
- `neptune/vast` owns Anouk's VAST advertisements, campaigns, MSISDN
  exceptions, and impression reporting backend domains.
- `neptune/backofficeapigateway` routes `/vast-service` traffic to the VAST
  internal API through Ocelot.
- `neptune/cdn-manager` owns Anouk's CDN manager, video file,
  transcode profile, origin/backup/server-group, and CDN report backend domains.
- `neptune/backofficeapigateway` routes `/cdn-manager-service` traffic to the
  CDN Manager internal API through Ocelot.
- `neptune/user-activity` appears to own Anouk's user-activity comment
  moderation backend domain.
- `neptune/backofficeapigateway` is the source-code-confirmed Ocelot gateway
  and ACL/auth service that matches Anouk's service-prefix architecture. It
  synchronizes downstream Swagger routes into ACL resources.

Unknowns:

- final cutover plan from Anouk modules to the new unified admin panel
- whether customer management overlaps with Anil or support systems
- whether hardcoded internal IPs in Anouk are still used

## Anil

URL: `https://filmnet-admin.scratnet.com`

Known source repository:

- `scrat/anil`

Source-code discovery:

- `knowledge/source-code-discovery/scrat-anil.md`

Known role:

- older admin panel
- current/legacy admin surface while the new unified admin panel is being built
- React/TypeScript admin frontend
- static frontend served by nginx
- communicates primarily with Scrat internal API
- exclusively backed by `scrat/scrat` `Api.Internal`
- used today by the content team and call center
- core catalog metadata
- categorization
- cast and crew metadata
- images
- widgets
- comments
- tags
- linking final video files to video content rows
- internal users, roles, menus, and resources
- public user reports
- subscriptions and subscription reports
- purchases
- payment reports
- discount code policies
- discount codes
- supplier data and supplier reports
- tracker policies and tracker reports
- live stream channels and conductor controls

Known capabilities:

- manage countries, genres, and categories
- manage actors, directors, and other cast/crew roles
- manage images used by content pages
- create and edit video content pages
- manage metadata, teasers, tags, images, and final file linkage
- manage website widgets such as sliders and banners
- manage city data
- moderate or manage customer comments
- manage video tags such as Cinema-Online, Exclusive, Documentary-foreign, and
  Theater
- manage admin menus/resources and user roles
- manage or view public users, subscriptions, purchases, payments, suppliers,
  tracker policies, channels, and conductors

Unknowns:

- exact database tables/domains behind each capability
- final cutover plan from Anil modules to the new unified admin panel
- whether Anil user management overlaps with Anouk user management
- whether website widgets affect only web or also mobile/TV placements

Active production modules:

- comments
- video content
- widgets
- casts
- tags
- categories

Retired or inactive:

- hardcoded nightly transcoding endpoints are not used because nightly has no
  transcoding
- hardcoded quiz API IP is not used

## FilmNet V2 Admin Panel

Known source repository:

- `filmnet-v2/filmnet-admin-panel`

Source-code discovery:

- `knowledge/source-code-discovery/filmnet-v2-filmnet-admin-panel.md`

Known role from source:

- Next.js App Router / React 19 / TypeScript admin frontend
- intended target replacement for both Anil and Anouk, so FilmNet eventually has
  one admin panel
- under development
- client-driven admin application using a central `apiClient`
- identity and RBAC management
- CMS pages, posts, media, settings, and cache clearing
- asset management with token/economics-style metadata observed in source, but
  this was copied from another project and is not current FilmNet production
  behavior
- payments, payment gateways, payment transactions, and manual top-up
- IPO orders and IPO settlement outbox/redrive
- localization/culture/resource-file management
- KYC levels and user compliance workflows
- email templates and email logs
- dashboard stats/config
- investor jobs and Hangfire link
- password and passkey/WebAuthn login

Known auth/access behavior:

- uses bearer-token auth against a backend API configured by
  `NEXT_PUBLIC_API_URL`
- stores access token, refresh token, and device id in JS-readable cookies
- filters navigation through dot-notation permission keys
- uses reCAPTCHA during login flows

Unknowns:

- final backend repo/API boundary consumed by `NEXT_PUBLIC_API_URL`
- final cutover plan from existing Anil/Anouk workflows
- final audit logging expectations for privileged admin operations; current
  copied project has no usable FilmNet audit model yet

## Placeholder Admin Repositories

### filmnet-vod/admin-panel

Source-code discovery:

- `knowledge/source-code-discovery/filmnet-vod-admin-panel.md`

Status:

- under development
- scanned `main` branch contained only the default GitLab README at the time of
  source discovery

Needs validation:

- whether implementation exists on another branch or repository
- whether it has been superseded by `filmnet-v2/filmnet-admin-panel`

### filmnet-vod/iplocator-panel

Source-code discovery:

- `knowledge/source-code-discovery/filmnet-vod-iplocator-panel.md`

Status:

- under development
- scanned `main` branch contained only the default GitLab README at the time of
  source discovery
- backend/service source for the same domain is
  `filmnet-vod/iplocator`

Needs validation:

- whether an IP locator / ISP range management UI exists elsewhere

## Product Impact Map

| Change Area | Likely Systems |
|---|---|
| Content metadata | Anil today; target migration to new admin panel |
| Video file/transcoding | Anouk, FTP/transcoder, Anil today; Mohammad CDN owns CDN Manager/transcoder backend; target migration to new admin panel |
| Subscription or promotion | Anouk today; Kamran Abdi owns payment/subscription backend; target migration to new admin panel |
| Legacy subscription/purchase/payment reports | Anil |
| Homepage or marketing placement | Anil, Anouk |
| Customer comments | Anil |
| Admin users or permissions | Anouk, Anil today; target migration to new admin panel |
| Live stream channel/conductor controls | Anil |
| VAST advertisements/campaigns | Anouk |
| CDN/video file operations | Anouk |
| Customer reports | Anouk |
| Watch stats reports | Anouk |
| Subscription plans, vouchers, discounts | Anouk, neptune/subscriptions; Kamran Abdi owns backend domain |
| Cinema online tickets | Anouk, neptune/subscriptions |
| VAST ads, campaigns, MSISDN exceptions, impression reports | Anouk, neptune/vast |
| CDN manager, video files, transcode profiles | Anouk, neptune/cdn-manager; Mohammad CDN owns backend domain |
| User activity comments/moderation | Anouk, neptune/user-activity |
| Backoffice gateway and ACL resources | Anouk, neptune/backofficeapigateway |
| Identity/RBAC in V2 admin | filmnet-v2/filmnet-admin-panel, new admin backend owned by Mohammad CDN; exact repo/API TBD |
| CMS pages/posts/media/settings in V2 admin | filmnet-v2/filmnet-admin-panel, new admin backend owned by Mohammad CDN; exact repo/API TBD |
| Payment gateways/transactions/manual top-up in V2 admin | filmnet-v2/filmnet-admin-panel, new admin backend owned by Mohammad CDN; payment/subscription domain owned by Kamran Abdi |
| KYC/compliance in V2 admin | filmnet-v2/filmnet-admin-panel, new admin backend owned by Mohammad CDN; exact repo/API TBD |
| IPO orders/settlement outbox | filmnet-v2/filmnet-admin-panel, new admin backend owned by Mohammad CDN; exact repo/API TBD |
