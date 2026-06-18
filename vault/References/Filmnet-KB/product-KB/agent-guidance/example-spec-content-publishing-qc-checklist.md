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
  - "example-spec-content-publishing-qc-checklist"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: product-KB/agent-guidance/example-spec-content-publishing-qc-checklist.md
source_sha: 975b739ea2200029109b37a508a1fbdb2895936a1342cca05c15626875f31ee4
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Example Product Spec: Content Publishing QC Checklist

## Title

Content Publishing QC Checklist Before Final File Linkage

## Status

- Draft

## Owner

- Product owner: Farzan Dalaee
- Engineering owner: Mohammad Allah Verdi ("Mohammad CDN") + Backend lead
- QA owner: Amir Sarshad
- Release owner: CTO + relevant team leads

## Summary

Add a required QC checklist to the content publishing workflow before a
transcoded video file can be linked to a video content row for production
playback. The goal is to reduce publishing mistakes around wrong file linkage,
missing audio tracks, missing subtitles, and unverified playback output.

## Problem

The current publishing workflow is split across Anil and Anouk. The content team
creates metadata in Anil, uploads the master MP4 through FTP, creates the video
file and audio/subtitle setup in Anouk, waits for transcode, then returns to
Anil to link the transcoded file to the content row.

This final linkage is high risk. If the wrong file is selected, or if audio,
subtitle, resolution, or playback validation is missed, users may see broken or
incorrect playback in production.

## Goals

- Make the final file-linking step safer before production playback visibility.
- Require explicit human confirmation for audio, subtitle, resolution, and
  playback checks.
- Create a simple audit trail for who completed the QC checklist and when.
- Keep the initial version manual-friendly because QA is currently manual.

## Non-Goals

- Do not rebuild the full Anil/Anouk publishing workflow.
- Do not change transcoder behavior.
- Do not change CDN routing, cache warming, or playback URL generation.
- Do not introduce automated audio/subtitle validation in the first version.
- Do not migrate this workflow into the new unified admin panel yet.

## Affected Surfaces

- Client apps: Indirectly affects all playback clients if bad content is linked.
- Admin panels: Anil and possibly Anouk, depending on final implementation
  boundary.
- Backend domains: Scrat catalog/internal APIs, CDN Manager video-file records.
- Data/reporting: QC checklist audit record.
- External partners: Third-party catalog export may be indirectly affected if
  published file state changes exported content availability.

## Current Behavior

1. Content team creates or edits the video content page in Anil.
2. Content team uploads the master MP4 to the transcoder server.
3. Content team creates the video file record in Anouk.
4. Content team adds audio tracks and subtitles in Anouk.
5. CDN Manager transcodes outputs through `Worker.Origin`.
6. Content team returns to Anil and links the transcoded file to the video
   content row.
7. QC is manual and not represented as a required structured checklist in the
   product workflow.

## Desired Behavior

Before final file linkage is allowed, the admin user must complete a QC
checklist confirming:

- correct title/content row
- correct transcoded video file
- expected output resolutions exist
- required audio tracks exist
- required subtitles exist
- admin preview player playback was checked
- content team understands this action may affect production playback

After completion, the system records who confirmed the checklist and when.

## User / Admin Workflow

1. Content team opens the video content file-linking screen in Anil.
2. User selects the candidate transcoded file.
3. System displays file metadata needed for verification, if available.
4. User opens or checks the admin preview player.
5. User completes the required QC checklist.
6. User submits the final linkage.
7. System saves the linkage and records the QC confirmation audit data.
8. QA validates playback on required clients after release or content publish.

## Business Rules

- Final file linkage cannot be submitted until all required checklist items are
  checked.
- Checklist completion must record admin user ID and timestamp.
- If file metadata is unavailable from CDN Manager, the UI must still show the
  checklist and mark missing metadata as needing manual verification.
- The checklist must be visible enough that the content team cannot accidentally
  bypass it.
- This workflow applies only to final production file linkage, not draft
  metadata editing.

## Edge Cases

- Transcode finished but one expected resolution is missing.
- Audio tracks were added after transcode and need manual confirmation.
- Subtitle list is empty for content that should have subtitles.
- Admin preview player fails to load even though the file exists.
- User tries to link a file to the wrong content title.
- CDN Manager metadata is temporarily unavailable.
- Existing already-linked content needs edit/relink behavior clarified.

## Acceptance Criteria

- Given an admin user selects a transcoded file, when required checklist items
  are incomplete, then final linkage is blocked.
- Given all required checklist items are completed, when the user submits final
  linkage, then the content row is linked and QC confirmation is saved.
- Given CDN Manager metadata is unavailable, when the user opens the linkage
  flow, then the checklist still appears and missing metadata is clearly
  represented as manual verification.
- Given a final linkage is saved, when an authorized admin views the content
  linkage history, then the QC confirmer and timestamp are visible or retrievable.
- Given QA checks the content after publish, when playback starts on at least
  one HLS-capable client and one MP4-only/TV path where applicable, then the
  correct content, audio, and subtitles are verified manually.

## Analytics And Observability

- Events/metrics needed:
  - QC checklist completed
  - final file linkage submitted
  - final file linkage blocked because checklist was incomplete
- Dashboards/logs/alerts:
  - no new production alert required for first version
  - admin action should be searchable in logs or audit history
- Data freshness expectations:
  - QC confirmation should be saved immediately with the linkage action

## QA Plan

- Manual QA scenarios:
  - checklist blocks incomplete linkage
  - checklist allows linkage after all required items are checked
  - missing metadata path is understandable
  - audit record is created
  - relink/edit behavior matches approved business rule
- Regression areas:
  - Anil video content editing
  - Anil final file linkage
  - Anouk video-file/transcode workflow
  - playback after publish
- Test data needed:
  - one movie with subtitles
  - one movie without subtitles
  - one series episode
  - one file with complete transcode outputs
  - one file with incomplete or unavailable metadata, if possible
- Devices/browsers/stores:
  - Camila web
  - Carla TV web if MP4 playback is affected
  - Android mobile
  - Android TV
  - iOS/KMP only if the content is expected to be validated there

## Rollout Plan

- Deploy order:
  - backend/API support if audit persistence is required
  - Anil UI update for checklist
  - QA validation in nightly/staging if available
  - production deploy after content team walkthrough
- Feature flag/config:
  - recommended for first rollout if easy in current admin architecture
- Migration/backfill:
  - no backfill required for existing linked content in first version
- Communication/training:
  - brief content team on checklist meaning and required QC behavior

## Rollback Plan

- Rollback trigger:
  - content team cannot publish content
  - linkage flow blocks valid content unexpectedly
  - audit persistence causes production errors
- Rollback owner:
  - Backend lead + Frontend lead; Mohammad CDN if CDN Manager data is involved
- Rollback steps:
  - disable feature flag if available
  - otherwise revert Anil checklist enforcement change
  - preserve already-created audit records
- Data recovery needs:
  - no destructive data change expected

## Approval Gate

Use `product-KB/ownership-and-approval.md`.

- Required approvers:
  - Farzan Dalaee
  - Mohammad Allah Verdi ("Mohammad CDN")
  - Backend lead
  - Frontend lead
  - QA
  - DevOps/Infrastructure if CDN/storage behavior is changed
- Approval status:
  - Not approved yet

## Open Questions

- Should QC audit data live in Scrat/Anil data, CDN Manager data, or a separate
  admin audit model?
- Should already-linked content require the checklist when relinking a file?
- Which exact metadata should be fetched from CDN Manager for the checklist?
- Should the checklist be implemented in Anil first or deferred to the new
  unified admin panel?
- Should this checklist become a hard production blocker, or should senior admins
  have an override permission?

## References

- Relevant Product KB files:
  - `product-KB/workflows/content-publishing.md`
  - `product-KB/ownership-and-approval.md`
  - `product-KB/domains/product-domain-map.md`
  - `product-KB/agent-guidance/spec-template.md`
- Relevant Engineering KB files:
  - `knowledge/workflows/content-publishing.md`
  - `knowledge/systems/admin-panels.md`
  - `knowledge/systems/service-map.md`
  - `knowledge/source-code-discovery/scrat-anil.md`
  - `knowledge/source-code-discovery/neptune-anouk.md`
  - `knowledge/source-code-discovery/neptune-cdn-manager.md`
