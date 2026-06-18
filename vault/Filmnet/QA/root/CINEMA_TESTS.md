---
tags:
  - filmnet
  - qa
aliases:
  - "CINEMA TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/CINEMA_TESTS.md
source_sha: a8941ee96e7d06b79fcc1137320b41f9b768221fbe436f1f037be0cbccc21510
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Cinema online UI tests

Sector **S12** — online cinema ticket flow (sessions, seats, countdown, purchase).

## Scope

- Deep link: `android://filmnet.ir/cinemaOnline/{videoId}/{referenceId}` (see `AppDeepLink.CinemaOnline`)
- In-app: cinema CTA from video detail → `CinemaOnlineTicketScreen`
- QA: **VOD-07** in [QA_UI_TEST_SCENARIOS.md](QA_UI_TEST_SCENARIOS.md)

## Status

| Layer | Android | iOS |
|-------|---------|-----|
| Completeness / shell | `CinemaOnlineTicketInstrumentedTest` | `CinemaOnlineTicketUITests` |
| Monkey | same class | same suite |

**KMP unit:** `CinemaOnlineTicketViewModelTest`, `CinemaOnlineTicketFormattingTest`, `CinemaOnlineTicketDiscountCodeTest`, `CinemaOnlineTicketPurchaseOutcomeTest`, `CinemaOnlineTicketPurchaseRequestTest` ✅

## Run

```bash
export FILMNET_UI_TEST_CINEMA_CONTENT_ID="<cinema-online-video-uuid>"
./scripts/run-cinema-ui-tests.sh
FILMNET_RUN_IOS_CINEMA_TESTS=1 ./scripts/run-cinema-ui-tests.sh
```

## Configuration

| Variable | Purpose |
|----------|---------|
| `FILMNET_UI_TEST_CINEMA_CONTENT_ID` | Staging video with `cinema_online` flag |
| `FILMNET_UI_TEST_CINEMA_MONKEY_ITERATIONS` | Monkey iteration count (default 48) |

## Tags

| Tag | Use |
|-----|-----|
| `cinema_ticket_screen` | Root ticket screen |
| `cinema_ticket_retry` | Invoice error retry |
| `cinema_ticket_discount_field` | Discount code field |
| `cinema_ticket_discount_apply` | Apply / remove discount |
| `cinema_ticket_pay` | Primary pay CTA |

## Honest ceiling

| Gap | Why not automated yet |
|-----|------------------------|
| Seat map interaction | Needs stable session fixture |
| Countdown = 0 expiry | Time-controlled fixture |
| Purchase / billing | Sandbox + reference id |
| Return refreshes detail | Notification / coordinator hook |

Parent index: [TEST_SECTORS.md](TEST_SECTORS.md) · [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md)
