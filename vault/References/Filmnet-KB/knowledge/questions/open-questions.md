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
  - "open-questions"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/questions/open-questions.md
source_sha: 4b68a802395771990990ca108339e53287a183c9a24d2bcdd0cf845c55c108ea
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Open Questions

Use this file to collect missing knowledge that must not be guessed.

Answered questions should be moved into the relevant knowledge files and then
removed from this backlog.

## Architecture And Platform

- What is the exact database ownership map by service/domain, especially for
  shared MSSQL databases and direct cross-service reads?
- Which services still run on VMs, and what is the migration plan to Kubernetes?
- Which production apps get config from ConfigMap versus Consul today?
- What is the standard observability target beyond `/__about/version` health
  endpoints?
- Which services have dashboards, alerts, logs, and on-call escalation paths?
- What is the official packager ownership and runtime boundary around
  nginx-vod/kaltura?
- What is the standard process for adding or changing a gRPC contract, including
  rollout, compatibility, and rollback?

## Admin Panels

- What is the final backend repo/API boundary for the fresh unified admin panel?
- Which current Anil and Anouk workflows will be rebuilt first in the new admin
  panel?
- What is the cutover plan from Anil/Anouk to the new unified admin panel?
- Which team owns final admin UX/product decisions while there is no dedicated
  Product or Design team?
- Should Anouk hardcoded internal-IP sessions still exist, or should they be
  removed?
- What does Anouk's `VITE_API_INTERNAL` currently do in production?
- Why does Anouk `sessionTest` point to production `https://api-v3.scratnet.com`,
  and is it still used?
- What audit logging model should exist for privileged admin operations in the
  new panel?
- Where is the implementation branch/source for `filmnet-vod/admin-panel` and
  `filmnet-vod/iplocator-panel`?

## Subscription, Payment, And Monetization

- What is the exact table/source-of-truth split between `neptune/subscriptions`,
  `filmnet-vod/payment`, and `filmnet-vod/filmnet.vod.subscription`?
- Is `XApiKey` middleware intentionally unused in
  `filmnet-vod/filmnet.vod.subscription`, or should it be enabled/removed?
- Which third-party clients besides Netbox are approved for
  `filmnet-vod/filmnet.vod.subscription`?
- What is the full provider runbook for payment gateway confirmation,
  reconciliation, retry, and rollback?
- What is the production plan for Homa SSO?
- Which gift subscription, SSO subscription, and campaign SMS paths in
  `filmnet-vod/payment` are active, and who approves each change type?

## CDN, Delivery, And Playback

- What is the complete cache invalidation workflow beyond "file path"?
- What is the production deployment map for `neptune/precache-agent`?
- Which edge hosts or data centers run `precache-agent` on port `8081`?
- What should `LOCAL_IP` point to on each edge: nginx edge, ATS shield, origin,
  or another local listener?
- Should `neptune/precache-manager` and `precache-agent` be protected by
  authentication, network allowlisting, or both?
- What is the canonical cache-type vocabulary between precache manager and
  agent: `hls`, `m3u8`, `mp4`, `both`, or another standard?
- What retention/cleanup policy should exist for the precache JSON status store?
- Should retry status updates and `MAX_CONCURRENT_DOWNLOADS` be wired into the
  active precache-agent runtime?
- Which Influx dashboards and alerts consume edge-monitoring metrics?
- What exact alert fires when no edge is available for a content type/use case?
- What is the incident escalation path for playback incidents that are not
  caught by edge monitoring?
- What is the detailed origin storage layout for master and transcoded files?
- What is the canonical content/video-file lifecycle state machine from upload
  to publish?
- Can subtitles/audio tracks be edited after transcode, and what happens to
  already-published files?
- How does Anil video-content file linkage map to CDN Manager video-file records?
- Is `Worker.DataPorter` still active anywhere, or fully historical?

## Content Publishing And Bulk Operations

- Should content publishing actions be audited? If yes, where should the audit
  live?
- Should recurring bulk actions eventually move into a safer admin workflow?
- What dry-run, approval, audit, and rollback process should exist for
  `filmnet-vod/bulkactions`?
- Who exactly is allowed to run `filmnet-vod/bulkactions` against production?
- Which current bulk-action use cases are still approved for production?
- Should third-party catalog export update automatically after content publish
  changes?

## Analytics, Reporting, And Recommendation

- What is the source-of-truth analytics event taxonomy across GA4, InTrack,
  Metrix, Firebase, backend events, and client apps?
- What alerting should exist for failed InTrack sync runs?
- What data freshness SLA should exist for InTrack?
- What reports exist or should exist for content operations and publishing
  health beyond watch metrics?
- What is the recommendation refresh SLA and failure-alerting policy?
- Who owns recommendation quality and feature-weight approval?
- What offline recommendation evaluation metrics should exist?
- Should older recommendation scripts be archived or removed, and by whom?
- If `neptune/ga4worker` is revived, which backend events should it send and
  what retry/dead-letter behavior is required?

## WatchStat And User Activity

- Where is the canonical `WatchStat.proto` maintained?
- Is `Filmnet.VOD.FileManager.Api` inside `filmnet-vod/watchstat` deployed or
  legacy?
- What SLA and ownership should apply to watch history and continue-watching
  accuracy?
- Should bookmark/rating/comment behavior have automated tests, despite current
  manual testing practice?
- How are user-activity stored procedures versioned and deployed in practice?

## Notifications

- What is the detailed SMS provider failover policy and when should provider
  order change?
- What monitoring/alerting exists for failed notification delivery?
- Should `/InTrackSSP/send` have stronger external access protection?
- Should notification provider failover, Hangfire delivery, and gRPC streaming
  receive automated tests?

## Client Applications

- What is the exact production browser support matrix for Camila?
- Is Camila PWA support fully active or partially active?
- What is the exact supported TV browser/device matrix for Carla?
- Which Android package names are active in each market?
- Does Netbox have a separate source flavor, separate repository, or only a
  backend `Store` header value?
- What are the active package names and signing/release owners for Cafe Bazaar,
  Myket, Huma/Homa, gPlus, SamElectronic, Huawei, and Netbox?
- Does Android offline viewing use DRM, encryption, or only local download
  storage?
- Should Sentry default PII collection remain enabled in Android clients?
- What is the App Store release process for the iOS/KMP rewrite?
- What feature parity target should exist between Android, iOS/KMP, Camila,
  Carla, and Android TV beyond the shared subscription page?
- Which clients support subtitles and audio-track selection today, and is this
  only for HLS-capable playback?
- Are the KMP `tvOSApp` and `webApp` targets intended production products or
  experimental code?
- What is the migration plan from `scrat/indra` Android/Android TV and legacy
  iOS to `github/benjimkh/Filmnet-KMP`?
- Should KMP Android market builds use separate Gradle flavors per store, or
  store-named copies of the production APK/AAB?
- What production observability stack should KMP clients use?

## IP Locator And Third-Party Data

- What is the production branch/source location for the IP locator panel
  implementation?
- What is the contract/versioning policy for `filmnet-vod/thirdpartydataservice`?
- What signed URL TTL/security model should apply to third-party exported
  playback URLs?
- Which third-party partners besides Rubika consume third-party data export?
- What approval process is required before adding a new external partner?

## Security, Secrets, And Compliance

- The current team answer says checked-in secret-looking values do not need
  removal because they are in config files. Is that the official security
  policy, or should we still create a cleanup/rotation standard?
- Which repositories contain credential-looking values that should be formally
  reviewed by Infra/DevOps?
- What is the approval path for privileged admin operations such as manual
  top-up, KYC changes, settlement redrive, and role changes?
- What production audit requirements exist for subscription, campaign, VAST,
  content publishing, and admin permission changes?

## Repository Hygiene

- Should committed `bin/` and `obj/` artifacts be removed from
  `neptune/cdndasbord`, and who should do it?
- Which repositories have deprecated projects that should be ignored by future
  AI/codebase analysis?
- Which repos have active code on non-default branches that were missed during
  the initial scan?
- Which services should get automated smoke tests first, given manual QA is the
  current test strategy?
