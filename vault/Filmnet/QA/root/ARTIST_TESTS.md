---
tags:
  - filmnet
  - qa
aliases:
  - "ARTIST TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/ARTIST_TESTS.md
source_sha: 28230a6f5ce40d48479aec2bcc22d97f02ec82c71beac38979143504538a087a
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Artist detail UI tests

Battery for **artist / person hub** — screen shell after deep navigation.

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Completeness | `FilmnetArtistDetailCompletenessInstrumentedTest` | `FilmnetArtistCompletenessUITests` | `artist_detail_screen` tag |
| Stress | `FilmnetArtistStressInstrumentedTest` | `FilmnetArtistStressUITests` | Open → back loops |
| Monkey | `FilmnetArtistMonkeyInstrumentedTest` | `FilmnetArtistMonkeyUITests` | Back + filmography taps |
| Empty filmography | `FilmnetArtistEmptyFilmographyInstrumentedTest` | `FilmnetArtistEmptyFilmographyUITests` | `artist_detail_empty_filmography` |

## Run

```bash
export FILMNET_UI_TEST_ARTIST_ID="<valid-staging-person-uuid>"
./scripts/run-artist-ui-tests.sh
FILMNET_RUN_IOS_ARTIST_TESTS=1 ./scripts/run-artist-ui-tests.sh
```

## Configuration

| Variable | Purpose |
|----------|---------|
| `FILMNET_UI_TEST_ARTIST_ID` | Staging person id (Android runner arg + iOS `FILMNET_UI_TEST_OPEN_ARTIST_ID`) |
| `FILMNET_UI_TEST_ARTIST_EMPTY_ID` | Person with zero videos (optional empty-suite) |
| `FILMNET_UI_TEST_ARTIST_STRESS_ITERATIONS` | Stress loop count (default 20) |
| `FILMNET_UI_TEST_ARTIST_MONKEY_ITERATIONS` | Monkey iteration count (default 48) |

Office fixtures are not required for the shell test; a valid API id is needed for content assertions beyond the tag.

## Tags

| Tag | Use |
|-----|-----|
| `artist_detail_screen` | Root artist hub |

## Honest ceiling (~85%)

| Gap | Why not automated |
|-----|-------------------|
| Filmography grid taps | Needs stable widget/API person id |
| Web embed person URLs | Native hub only; legacy web path separate |

See [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md).
