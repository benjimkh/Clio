---
tags:
  - filmnet
  - mobile
aliases:
  - "SIMULATOR RDAR 45025538"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: ios
source_repo: filmnet-kmp
source_path: docs/ios/SIMULATOR_RDAR_45025538.md
source_sha: 6d252b1d596ac84fbb2e598180cd896903bc80985a360a155f7d182a4aedf072
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Simulator: red status bar `rdar:45025538` (iPhone 12 / 13 mini)

**Symptom:** A solid red bar at the top of the simulator showing `rdar:45025538` (on Home screen and in apps). Layout width may be wrong (e.g. 320pt instead of 375pt on mini).

**Cause:** Known **iOS Simulator** bug — UIKit cannot find a status-bar visual provider for certain notch **mini** form factors. Not caused by Filmnet. Physical devices are typically unaffected.

**Apple discussion:** [Developer Forums thread 807280](https://developer.apple.com/forums/thread/807280) (community feedback **FB21021964**).

---

## Quick fixes (pick one)

### 1. Repo script (recommended)

```bash
# Boot a healthy fallback simulator (iPhone 12, same notch class, correct width)
./scripts/fix-simulator-rdar-45025538.sh --boot-fallback

# Session workaround on a booted 12/13 mini (manual tap still required)
./scripts/fix-simulator-rdar-45025538.sh --workaround-on-mini
```

### 2. Manual workaround (per simulator boot)

On the **12 mini** or **13 mini** simulator:

1. **Settings → Developer → Display Zoom (View)**
2. Select **Larger Text**
3. Switch back to **Default**

The red bar often disappears until the next cold boot of that simulator.

### 3. Use a different simulator in Xcode

Prefer **iPhone 12** (non-mini), **iPhone 14**, or **iPhone 17** for daily work. Reserve **12 mini** / **13 mini** only when you need exact 360×780pt layout.

Override for UI tests:

```bash
FILMNET_IOS_TEST_DESTINATION='platform=iOS Simulator,name=Filmnet iPhone 12' \
  ./scripts/run-ios-ui-tests.sh
```

### 4. CoreSimulator reset (after mixed Xcode installs)

If you installed/upgraded multiple Xcode versions and mini simulators stay broken:

```bash
./scripts/fix-simulator-rdar-45025538.sh --reset-private-frameworks
```

Requires `sudo`, quits Simulator, removes `/Library/Developer/PrivateFrameworks`, then reopens Simulator so Xcode reinstalls matching components.

---

## Affected vs OK (reported)

| Simulator | Often broken | Usually OK |
|-----------|--------------|------------|
| iPhone 12 mini, 13 mini | Yes | — |
| iPhone 12, 14+, 17, 16e | — | Yes |

iOS runtime version is usually **not** the deciding factor; **device type** is.

---

## Console log

```text
No status bar visual provider for screen <UIScreen: ... bounds: {{0, 0}, {360, 780}} ...>
Please see rdar://45025538.
```

---

## See also

- [IOS_DEVELOPMENT.md](../development/IOS_DEVELOPMENT.md)
- [UI_TESTS_SETUP.md](UI_TESTS_SETUP.md)
