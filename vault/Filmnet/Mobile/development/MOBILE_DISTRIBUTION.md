---
tags:
  - filmnet
  - mobile
aliases:
  - "MOBILE DISTRIBUTION"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/MOBILE_DISTRIBUTION.md
source_sha: 6225ded808450a1e8d187680570844d2bffa9be6433e39f0877104d66eb46aa2
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Mobile distribution builds

**Hub:** [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md)  
**Script:** [`scripts/distribute-mobile.sh`](../../scripts/distribute-mobile.sh)

---

## Commands

```bash
./gradlew assembleMobileDistributionAndroid   # Play AAB + production/staging APKs
./scripts/distribute-mobile.sh                # Copies to dist/ (+ optional IPA on macOS)
```

---

## Outputs

| Output | Use |
|--------|-----|
| `bundle/productionRelease/*.aab` | Google Play |
| `apk/production/release/*.apk` | Website / sideload |
| `apk/staging/release/*.apk` | Nightly / QA |

Store-named APK **copies** (Myket, Cafe Bazaar):

```bash
STORE_ALIASES="myket cafebazaar" ./scripts/distribute-mobile.sh
```

Same binary unless you add Gradle **product flavors**.

---

## Signing

- **`keystore.properties`** at repo root (never commit)
- Env vars: `SKIP_ANDROID`, `DIST_ROOT`, … (see script header comments)

---

## iOS

On macOS, `distribute-mobile.sh` can copy an IPA when an archive/export step has been run — see script for current behavior.

### Build number (TestFlight / App Store)

Archiving the **iosApp** scheme (Xcode **Product → Archive** or `xcodebuild archive -scheme iosApp`) runs the **Filmnet VOD** target deployment script `scripts/ios-archive-apply-build-number.sh`, which increments `CURRENT_PROJECT_VERSION` by 1 and sets `CFBundleVersion` on the built app (Organizer / TestFlight read this value). Updated files:

- `apps/iosApp/Configuration/Config.xcconfig`
- Test targets in `iosApp.xcodeproj` (hardcoded copies)
- `gradle.properties` → `filmnet.productionMinVersionCode` (Android production floor stays aligned)

Skip the bump: `FILMNET_SKIP_BUMP_IOS_BUILD=1` (Xcode scheme env or export before `distribute-mobile.sh`).

Manual bump only: `./scripts/bump-ios-build-number.sh` (dry-run: `DRY_RUN=1`).
