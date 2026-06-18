---
tags:
  - filmnet
  - qa
aliases:
  - "README"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/README.md
source_sha: 9be52a74767581491953e1486fec976809c83123ac10a8688980e08d92fadcc5
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Testing

## Start here

| Document | Role |
|----------|------|
| **[TEST_SECTORS.md](TEST_SECTORS.md)** | App split into **15 sectors** — one test plan per product area |
| [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md) | QA scenario IDs → automated suites |
| [TEST_PLAN.md](TEST_PLAN.md) | Per-file checklist + legacy Part numbers |
| [JIRA_TEST_SECTORS_BACKLOG.md](JIRA_TEST_SECTORS_BACKLOG.md) | Jira backlog for open sector work (FS-2088) |
| [QA_UI_TEST_SCENARIOS.md](QA_UI_TEST_SCENARIOS.md) | Manual + automation steps |

## Sector docs & scripts

| Sector | Doc | Android / iOS runner |
|--------|-----|----------------------|
| Shell | [SHELL_TESTS.md](SHELL_TESTS.md) | `./scripts/run-shell-ui-tests.sh` |
| Auth | [AUTH_TESTS.md](AUTH_TESTS.md) | `./scripts/run-auth-ui-tests.sh` |
| Home | [HOME_TESTS.md](HOME_TESTS.md) | `./scripts/run-home-ui-tests.sh` |
| Search | [SEARCH_TESTS.md](SEARCH_TESTS.md) | `./scripts/run-search-ui-tests.sh` |
| Category | [CATEGORY_TESTS.md](CATEGORY_TESTS.md) | `./scripts/run-category-ui-tests.sh` |
| Video detail | [VIDEO_DETAIL_TESTS.md](VIDEO_DETAIL_TESTS.md) | `FILMNET_UI_TEST_CONTENT_ID=… ./scripts/run-video-detail-ui-tests.sh` |
| Player | [PLAYER_TESTS.md](PLAYER_TESTS.md) | `FILMNET_UI_TEST_CONTENT_ID=… ./scripts/run-player-ui-tests.sh` |
| Profile | [PROFILE_TESTS.md](PROFILE_TESTS.md) | `./scripts/run-profile-ui-tests.sh` |
| Packages | [PACKAGES_TESTS.md](PACKAGES_TESTS.md) | `./scripts/run-packages-ui-tests.sh` |
| Downloads | [DOWNLOADS_TESTS.md](DOWNLOADS_TESTS.md) | `./scripts/run-downloads-ui-tests.sh` |
| Artist | [ARTIST_TESTS.md](ARTIST_TESTS.md) | `FILMNET_UI_TEST_ARTIST_ID=… ./scripts/run-artist-ui-tests.sh` |
| Cinema | [CINEMA_TESTS.md](CINEMA_TESTS.md) | 🔲 |
| International | [INTERNATIONAL_TESTS.md](INTERNATIONAL_TESTS.md) | 🔲 |
| Tablet | [TABLET_TESTS.md](TABLET_TESTS.md) | Tablet AVD (see doc) |

**All sectors (Android):** `./scripts/run-all-ui-tests.sh`  
**Fixtures:** [AUTH_TEST_ACCOUNTS.md](AUTH_TEST_ACCOUNTS.md)  
**Device skill:** `.cursor/skills/filmnet-android-ui-tests/`
