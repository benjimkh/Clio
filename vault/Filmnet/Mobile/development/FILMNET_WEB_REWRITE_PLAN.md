---
upstream_removed_at: 2026-06-14T12:19:59+00:00
tags:
  - filmnet
  - mobile
  - development
categories:
  - teams
  - mobile
  - development
aliases:
  - "FILMNET WEB REWRITE PLAN"
created: 2026-06-12
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/FILMNET_WEB_REWRITE_PLAN.md
source_sha: 2299416e29804f2f8b7d62af437f930751d9deee7832871a2150b245e9189690
synced_at: 2026-06-12T19:34:56+00:00
upstream_status: removed
clio_mirror: true
---

> ⚠ Removed from upstream repo (2026-06-14T12:19:59+00:00)

# filmnet.ir full rewrite plan

**Status:** In progress · June 2026  
**Audience:** Product, web team, anyone planning the rebuild  
**Repo (local):** `/Users/benji/Desktop/Develop/filmnet-web` → publish to `scrat/filmnet-web` when ready

---

## TL;DR

We are **fully rewriting** filmnet.ir — not patching the old Camila or Carla codebases.

- **One new app** (`scrat/filmnet-web`) replaces both today's sites.
- **One URL:** `filmnet.ir` for everyone. `tv.filmnet.ir` goes away (redirect).
- **Two experiences, automatic:** phones/desktops get the full site; TVs and weak devices get a light TV UI (what Carla does today).
- **Optional PWA:** install on home screen (phones/desktop), with safe caching rules.
- **Modern stack:** Next.js 15, hls.js, our own player UI, new VAST layer — no video.js 7.
- **Modular + clean architecture:** feature packages with domain / data / presentation layers — same mental model as Filmnet-KMP (`features/home`, `core/network`, etc.).
- **Well documented:** every package has a README; repo has architecture guides, ADRs, and a parity matrix — not tribal knowledge.
- **Cross-tab session fix:** opening a new tab must keep you logged in — today's Camila breaks this (see [§ Session persistence](#session-persistence--cross-tab-auth-known-bug)).
- **Done when:** every page and feature from today's web works on the new app, then we flip DNS and archive Camila + Carla.
- **Delivery order:** **whole website first, player last** — browse, auth, commerce, and every page ship on `beta` before playback/VAST (see [§ Delivery strategy](#delivery-strategy-website-first-player-last)).

**Timeline:** about 7–10 months with 1–2 web engineers.

**Architecture reference:** [CLEAN_ARCHITECTURE_STANDARDS.md](../architecture/CLEAN_ARCHITECTURE_STANDARDS.md) (KMP) — web repo mirrors the same layer rules in TypeScript.

---

## Non-negotiable rules (always)

**How we implement is flexible. These rules are not.** Every phase, every PR, every agent session.

| # | Rule | Enforced by |
|---|------|-------------|
| 1 | **Modular monorepo** — `apps/site` thin; logic in `packages/features/*` + `packages/core/*` | ESLint boundaries + `npm run verify` |
| 2 | **Clean architecture layers** — `domain` → `data` → `presentation` → `ui` per feature | `filmnet-web/docs/CLEAN_ARCHITECTURE.md` + architecture script |
| 3 | **Dependency rule** — inward only; `domain/` pure TS (no React, Next, fetch, DTOs) | Code review + verify script |
| 4 | **MVVM equivalent** — `use*ViewModel` hooks; UI binds state only | Same as KMP ViewModel pattern |
| 5 | **Localize all user-visible strings** — `packages/i18n` (like `StringKey.kt`) | No hardcoded copy in UI |
| 6 | **Design tokens only** — `design-system-web` (like KMP `designSystem`) | No magic hex/spacing |
| 7 | **BFF + HttpOnly session (full tier)** — no raw tokens in client JS | [§ Session persistence](#session-persistence--cross-tab-auth-known-bug) + SECURITY.md |
| 8 | **Security program P0** — headers, allowlist, open-redirect, rate limits | [§ Web security program](#web-security-program) |
| 9 | **Website first, player Phase 6** — `/play` stub until playback phase | CONTRIBUTING + verify script |
| 10 | **No Camila/Carla copy-paste** — parity spec only; greenfield rewrite | Review |
| 11 | **TV-lite UI = pixel perfect vs tv.filmnet.ir** — `tokensTvLite`; Carla is visual QA only | TV_LITE_DESIGN_REFERENCE.md + screenshot sign-off |
| 12 | **TV-lite input = mouse + keyboard/remote** — `spatial-nav`; arrow/Enter/D-pad; hover = focus | Mouse-only shelves, Tab-driven TV UX |
| 13 | **Document** — package README, PARITY_MATRIX, ADRs for big decisions | Phase gates |
| 14 | **Tests ~95% coverage** — Vitest + coverage gate in `npm run verify`; see `filmnet-web/docs/TESTING.md` | Untested domain/data, coverage regressions |
| 15 | **Graphify** — workspace sync with Filmnet-KMP; agents query before grep | Stale or missing `graphify-out` |
| 16 | **SSSS security** — bulletproof vs penetration; `verify:security` + Phase 7 pen test pass before DNS cutover | Open redirect, XSS, SSRF, tokens in JS, missing CSP |
| 17 | **Filmnet agent rules** — no commit unless asked; match existing style | [AI_AGENTS.md](./AI_AGENTS.md) |

**Agent entry point:** `filmnet-web/AGENTS.md` (sibling repo)  
**Verify before done:** `cd ../filmnet-web && npm run verify`

---

## Table of contents

1. [Non-negotiable rules (always)](#non-negotiable-rules-always)
2. [What “full rewrite” means](#what-full-rewrite-means)
3. [What we're building](#what-were-building)
4. [Runtime architecture (one URL, two tiers)](#runtime-architecture-one-url-two-tiers)
5. [Session persistence & cross-tab auth (known bug)](#session-persistence--cross-tab-auth-known-bug)
6. [Modular clean architecture (code)](#modular-clean-architecture-code)
7. [Documentation standards](#documentation-standards)
8. [Tech choices](#tech-choices)
9. [Every page we must ship](#every-page-we-must-ship)
10. [Every feature we must ship](#every-feature-we-must-ship)
11. [PWA (installable web app)](#pwa-installable-web-app)
12. [Delivery strategy (website first, player last)](#delivery-strategy-website-first-player-last)
13. [Phases and timeline](#phases-and-timeline)
14. [Web security program](#web-security-program)
15. [How this relates to the KMP mobile apps](#how-this-relates-to-the-kmp-mobile-apps)
16. [Risks](#risks)
17. [First milestone (~8 weeks)](#first-milestone-8-weeks)
18. [Appendix](#appendix)

**Legend used below**

- **Full tier** — desktop + mobile browser (today's filmnet.ir experience)
- **TV-lite tier** — simplified UI for TV remotes and low-spec devices (today's tv.filmnet.ir)
- **Both** — same URL, different UI depending on device
- **Phase** — which delivery phase owns the work (0–6)

---

## What “full rewrite” means

Today production web is split across two old codebases:

| Today | Repo | URL |
|-------|------|-----|
| Full website | `scrat/camila` | filmnet.ir |
| TV-light web | `scrat/carla` | tv.filmnet.ir |

**We will not keep maintaining those repos.** Camila and Carla become **reference only** — we read them to check “does the new site do the same thing?” — then we write fresh code in `filmnet-web`.

### We will

- Start a **new greenfield monorepo** with no copied legacy folders
- Use **modular clean architecture** — feature packages with domain / data / presentation layers
- Use **modern dependencies only** (Next.js 15, not Next 11)
- Rebuild player, ads, network layer, and PWA from scratch
- **Document** architecture, ADRs, and per-package READMEs from day one
- Ship **100% page and feature parity** before cutover
- **Archive** Camila and Carla after launch

### We will not

- Incrementally upgrade Camila/Carla in place
- Copy-paste old components into the new app
- Launch a “browse-only” site and call it done
- Run two web products forever

**Cutover = replace.** After launch, `filmnet.ir` serves only the new app.

---

## What we're building

A **modular monorepo** with one deployable Next.js app (`apps/site`) that:

1. Serves all of today's filmnet.ir **pages and features**
2. Automatically picks **full** or **TV-lite** UI based on device
3. Offers an **optional PWA** install (full tier)
4. Keeps the same **API** (`filmnet.ir/api-v2`) and **URLs** users and Google already know
5. Uses a **new playback stack** (hls.js + Filmnet player chrome, not video.js)
6. Keeps **business logic in feature packages** (domain → data → presentation) — same clean architecture as Filmnet-KMP

Mobile Android/iOS apps stay on KMP — this plan is **web only**.

---

## Runtime architecture (one URL, two tiers)

How the **deployed product** behaves — separate from how we **organize code** (see next section).

```
User opens filmnet.ir
        ↓
CDN serves the new Next.js app
        ↓
Server renders HTML (good for Google + link previews)
        ↓
“Which experience?” → cookie fn_exp = full | tv-lite
        ↓
Full tier: rich UI + PWA service worker
TV-lite:   simple UI + remote/D-pad navigation (no heavy PWA on weak TVs)
        ↓
Same backend API as today
```

### Full tier (phones, desktops, capable TVs)

- Rich layout like today's filmnet.ir (Camila parity)
- hls.js for streaming + our own player controls
- PWA install available
- Ads via IMA SDK or our new `vast-web` layer (decide in Phase 0)

### TV-lite tier (TV browsers, low-spec devices)

- **Pixel-perfect** layout vs today's **tv.filmnet.ir** (Carla) — same colors, typography (Dana), spacing, card ratios, focus rings, header, shelves, D-pad overlay
- **Greenfield reimplementation only** — Carla is screenshot/QA reference; **no code copy** into `filmnet-web`
- Tokens: `packages/design-system-web` → `tokensTvLite`; full spec in `filmnet-web/docs/TV_LITE_DESIGN_REFERENCE.md`
- **Mouse + keyboard/remote** — dual input parity: spatial navigation (`spatial-nav`), arrow keys, Enter, on-screen D-pad; `:hover` matches `:focus` ring
- Remote / D-pad navigation
- Lighter player (native video + hls.js when needed)
- Ads via `vast-web` only (proven on Tizen today)
- Service worker usually **off** — old TV browsers break with heavy SW

### User overrides

Footer links: **“نسخه تلویزیون”** / **“نسخه کامل”** to force a tier.

### tv.filmnet.ir

Permanent **301 redirect** to the same path on `filmnet.ir`. Keep the hostname as an alias for 6–12 months, then retire.

---

## Session persistence & cross-tab auth (known bug)

**Symptom:** User is logged in on filmnet.ir in one tab. They open the same site in a **new tab** (Cmd+click, “Open in new tab”, duplicate tab) and appear **logged out** — or must pick profile / log in again.

This is a **P0 parity bug** in production Camila. The rewrite must fix it in `packages/core/storage` before Phase 4 ships to users.

### What users expect

| Action | Expected |
|--------|----------|
| Open new tab to `filmnet.ir` | Same login + profile as other tabs |
| Log in on tab A | Tab B (already open) updates to logged-in within ~1s |
| Log out on tab A | All tabs log out |
| Close browser, reopen next day | Still logged in (until token expiry / explicit logout) |
| TV browser restart | Still logged in (Carla already targets this via cookies) |

### Root causes in today's code (Camila audit)

**1. Camila never writes auth tokens to cookies on login**

Carla writes both `lscache` and `access_token` / `profile_access_token` cookies on login. Camila keeps tokens only inside `lscache.set('state', …)` via React `CacheProvider` — no cookie mirror. New tabs depend entirely on reading `lscache` on mount; SSR and middleware never see the session.

**2. SSO session check breaks every new tab (Tapsi / Bale)**

`CacheProvider` pairs `lscache.get('sso-login')` (localStorage, shared) with `sessionStorage.getItem('sso-login')` (per-tab only). On a **new tab**, sessionStorage is empty while localStorage still has the flag → `clearSSoSession()` runs and wipes auth. See `scrat/camila` → `common/CacheProvider/CacheProvider.tsx` (mount `useEffect`, SSO flag check).

Any user who ever logged in via SSO hits this on every new tab.

**3. No cross-tab auth sync**

Camila listens to `storage` events for **system messages** only — not for login/logout. Logging in on tab A does not notify tab B. A tab that was already open as a guest stays a guest until manual refresh.

**4. Logout path corrupts storage format**

401 handlers write raw JSON to `localStorage.setItem('lscache-state', …)` while normal auth uses `lscache.set('state', …)`. These are different encodings on the same key prefix — can desync or clear state unexpectedly.

**5. SSR / personalized API calls miss the token**

`publicApi` reads cached user id but does **not** attach `Authorization` or `X-Profile-Token` on server-side requests. A new tab’s first paint can show anonymous shelves even when client storage has a token.

### Required design in `packages/core/storage`

One **`SessionStore`** interface used by `core/network`, auth feature, and middleware — no ad-hoc `lscache` in components.

```
SessionStore (domain interface)
  ├── read(): Session | null
  ├── write(session): void      # atomic: all stores or rollback
  ├── clear(): void
  └── subscribe(cb): unsubscribe

Implementations (tier-dependent — see security §):
  ├── HttpOnlyCookieAdapter    # full tier primary — token not readable by JS
  ├── ServerSessionBridge      # Next.js route handlers read cookie → call api-v2
  ├── LocalSessionAdapter      # tv-lite fallback only — TV browsers that drop cookies
  └── BroadcastSessionSync     # signals only — never ships raw tokens cross-tab
```

**Write rules (every login, profile pick, logout):**

1. **Full tier:** set **`HttpOnly` + `Secure` + `SameSite=Lax`** cookies for access + profile tokens. Browser shares cookies across tabs automatically — no need to copy tokens in JS.
2. **TV-lite tier:** dual-write cookie + localStorage when TV browser drops cookies (Carla pattern) — shorter TTL, documented degraded mode.
3. **SSR / RSC:** middleware and route handlers read HttpOnly cookies server-side; tokens never appear in client bundles or `window`.
4. **Cross-tab sync:** broadcast `{ type: 'SESSION_CHANGED' | 'SESSION_CLEARED' }` only — **not** the token string. Other tabs call `SessionStore.read()` or refetch `/api/auth/session`.
5. **SSO** — never gate session validity on `sessionStorage` alone.
6. **Logout** — clear cookies + localStorage + server session; broadcast `SESSION_CLEARED` to all tabs.

**`core/network`:** client calls go through a **BFF proxy** (`/api/...`) on full tier so the browser never attaches Bearer tokens from JS. TV-lite may call api-v2 directly with token from `SessionStore` when proxy is impractical on weak hardware.

### Security safeguards (sharing session across tabs)

Yes — staying logged in across tabs means the **browser must share session state** (cookies and/or storage). That is normal for every major site (Google, Netflix, etc.). The goal is to share **session**, not to expose **tokens to JavaScript** more than necessary.

#### Threat model

| Threat | Why cross-tab matters | Mitigation |
|--------|----------------------|------------|
| **XSS** (injected script) | JS can read `localStorage` and non-HttpOnly cookies | HttpOnly cookies; strict CSP; sanitize UI; no token in React state on full tier |
| **CSRF** (evil site triggers authenticated action) | Cookies auto-send on requests | `SameSite=Lax`; mutations via POST + custom header; BFF validates origin |
| **Token in URL / logs** | Leaked via referrer or analytics | Never put tokens in query strings; `Referrer-Policy: strict-origin-when-cross-origin` |
| **Extensions / malware** | Can read page storage | Same as XSS — minimize JS-visible secrets; short-lived access token |
| **Shared / stolen device** | Physical access to open tabs | Profile PIN; session list + kill (`/user/devices`); logout clears all tabs |
| **Network sniffing** | Token intercepted in transit | HTTPS only; `Secure` cookie flag; HSTS |

#### Tiered storage strategy (recommended)

| Tier | Primary store | JS can read token? | Cross-tab mechanism |
|------|---------------|-------------------|---------------------|
| **Full** (desktop / mobile) | HttpOnly cookies | **No** | Browser cookie jar (built-in) |
| **TV-lite** | HttpOnly cookie + localStorage backup | Yes (backup only) | Cookie jar + `SESSION_CHANGED` signal |

**Full tier flow (most secure):**

```
Login → api-v2 returns tokens
     → Next.js Route Handler sets HttpOnly cookies (response Set-Cookie)
     → Client stores only: user display info + "isAuthenticated" flag (no raw token)
New tab → browser sends cookies automatically
        → SSR/middleware reads cookies server-side → personalized HTML
Client fetch → same-origin /api/proxy/... → server adds Authorization → api-v2
```

**What we do not do on full tier:**

- Store `access_token` in `localStorage` (today's Camila pattern — XSS-stealable)
- Pass tokens through `BroadcastChannel` or `postMessage`
- Log tokens to Sentry / console / analytics

**TV-lite exception:** some Samsung/LG browser engines clear HttpOnly cookies on exit or reject them in iframe contexts. Keep localStorage **backup** with **shorter max-age** (e.g. align with refresh token TTL, not “forever”). Document in `docs/SESSION.md` as accepted tradeoff for TV compatibility.

#### BFF proxy pattern (full tier)

```
Browser                    Next.js (filmnet.ir)              api-v2
   │                              │                          │
   │  GET /api/proxy/widgets      │                          │
   │  Cookie: fn_session=***      │                          │
   │ ────────────────────────────►│  read HttpOnly cookie    │
   │                              │  Authorization: Bearer … │
   │                              │ ────────────────────────►│
   │◄──────────────────────────── │◄──────────────────────── │
```

Benefits: token never in client JS; works across tabs via cookies; SSR and client use same auth path.

#### Existing Filmnet controls (keep)

- **Device id** header + backend session limits (kill other sessions on login)
- **Profile PIN** (`profile_access_token`) — separate HttpOnly cookie; kids profile age gate (451)
- **401 → logout** — clear all storage adapters atomically
- **Token expiry** — respect api-v2 TTL; refresh flow via server route, not client-stored refresh secret in localStorage

#### Security checklist (Phase 1 gate)

- [ ] Full tier: access token in **HttpOnly** cookie only
- [ ] Profile token in separate HttpOnly cookie (`X-Profile-Token` added server-side)
- [ ] `Secure`, `SameSite=Lax`, `Path=/` on all session cookies
- [ ] CSP header blocks inline script (nonce-based for GTM exception documented in ADR)
- [ ] Cross-tab channel sends **signals only**, never token payloads
- [ ] Logout clears cookies + localStorage + broadcasts to all tabs
- [ ] Pen test item: XSS cannot exfiltrate token on full tier (HttpOnly)

### Phase gates & tests

| When | Requirement |
|------|-------------|
| Phase 1 | `SessionStore` scaffold + `docs/SESSION.md` |
| Phase 1 exit | E2E: login tab A → open tab B → header shows logged-in user |
| Phase 1 exit | E2E: login tab A → existing tab B updates without refresh |
| Phase 4 | SSO login → new tab still authenticated |
| Phase 4 | Profile token survives new tab (continue watching shelf visible) |

Document in `docs/SESSION.md` and ADR `0006-session-storage-and-cross-tab-sync.md`.

---

## Modular clean architecture (code)

The new repo is a **modular monorepo**. Business logic lives in **feature packages** and **core infrastructure packages** — not in Next.js route files.

This mirrors Filmnet-KMP: `features/home` owns home logic; `apps/androidMobileApp` only wires UI. Same rule here: **`apps/site` is thin**; features own behavior.

### Design principles (same as KMP)

| Principle | Web implementation |
|-----------|-------------------|
| **Dependency rule** | Dependencies point **inward**. `domain/` imports nothing from React, Next, or `data/`. |
| **Separation of concerns** | API calls in `data/`, rules in `domain/`, UI state in `presentation/`, pages in `apps/site`. |
| **Testability** | Use cases and repositories are unit-tested without a browser. |
| **Framework independence** | `domain/` is plain TypeScript — portable, no JSX. |

### Monorepo layout

```
scrat/filmnet-web/
├── apps/
│   └── site/                    # Next.js 15 — routes, layouts, SSR, tier shell ONLY
│       ├── app/                 # App Router pages (thin wrappers)
│       ├── shell/               # Header, footer, tier layout, error boundaries
│       └── di/                  # Root DI container — wires all packages
│
├── packages/
│   ├── core/                    # Shared infrastructure (like KMP core/*)
│   │   ├── network/             # HTTP client, auth headers, 401 handling
│   │   ├── storage/             # SessionStore — cookies + localStorage + cross-tab sync
│   │   ├── domain/              # Cross-feature types (UserId, ContentId, Result)
│   │   └── analytics/           # GTM / GA4 / Sentry adapters
│   │
│   ├── features/                # One package per product area (like KMP features/*)
│   │   ├── home/
│   │   ├── content/             # Detail, categories, genres, search
│   │   ├── player/              # Watch page orchestration (uses player-web)
│   │   ├── auth/
│   │   ├── profile/
│   │   ├── library/             # Bookmarks, history, continue watching
│   │   ├── commerce/            # Packages, IPG, direct debit
│   │   ├── cinema/
│   │   └── live/
│   │
│   ├── player-web/              # Playback engine — hls.js, native video, controls API
│   ├── vast-web/                # VAST/VMAP state machine (Carla behavior, clean rewrite)
│   ├── spatial-nav/             # TV D-pad / focus management
│   ├── tier-detection/          # UA + capability probe → fn_exp cookie
│   ├── design-system-web/       # Tokens, primitives (aligned with KMP designSystem)
│   └── i18n/                    # String keys + fa/en catalogs (like StringKey.kt)
│
├── docs/                        # Repo-level documentation (see § Documentation)
├── e2e/                         # Playwright — desktop, TV UA, PWA
└── tooling/                     # ESLint boundary rules, shared tsconfig, codegen
```

### Standard feature module structure

Every package under `packages/features/*` follows the same layout as KMP `features/home`:

```
packages/features/home/
├── src/
│   ├── domain/
│   │   ├── HomeRepository.ts          # interface — what home needs from data
│   │   ├── FetchHomeWidgetsUseCase.ts # business entry point
│   │   └── model/
│   │       ├── HomeData.ts            # domain models (not DTOs)
│   │       └── Widget.ts
│   ├── data/
│   │   ├── api/
│   │   │   ├── HomeApi.ts             # interface
│   │   │   └── HomeApiImpl.ts         # api-v2 calls
│   │   ├── model/
│   │   │   ├── WidgetDto.ts
│   │   │   └── HomeMapper.ts          # DTO → domain (never leak DTOs upward)
│   │   └── repository/
│   │       └── HomeRepositoryImpl.ts
│   ├── presentation/
│   │   ├── useHomeViewModel.ts        # hook: state + events (KMP ViewModel equivalent)
│   │   ├── HomeState.ts               # Loading | Success | Error
│   │   └── HomeEvent.ts
│   ├── ui/                            # React components — bind state only, no API calls
│   │   ├── HomePageFull.tsx           # full-tier layout
│   │   └── HomePageTvLite.tsx         # tv-lite layout
│   ├── router/
│   │   └── HomeRouter.ts              # navigation contracts (optional per feature)
│   └── di/
│       └── homeModule.ts              # registers api → repo → use case → hook
├── README.md                          # purpose, public API, how to test
├── package.json
└── tsconfig.json
```

### Layer rules (enforced in code review + ESLint)

**Domain (`domain/`)**

- Repository interfaces, use cases, domain models
- **No** React, Next, `fetch`, cookies, or DTOs
- Pure functions and interfaces only

**Data (`data/`)**

- Implements `*Repository` from domain
- Owns DTOs, mappers, and `api-v2` paths
- Maps errors to domain `Result` / typed errors
- Never imported by `presentation/` directly — only via use cases

**Presentation (`presentation/` + `ui/`)**

- `use*ViewModel` hooks expose `state` + `dispatch(event)` — same contract as KMP ViewModels
- `ui/` components receive props / hook output; **no** `fetch`, no business `if` chains
- Tier-specific layouts (`*Full` vs `*TvLite`) share the **same** view model

**App shell (`apps/site`)**

- Route files: parse params, pick tier, render feature `ui/` entry
- Middleware: tier cookie, auth gate, redirects (deep links)
- **Forbidden:** widget logic, payment rules, player state machines in `app/**/*.tsx`

### Infrastructure packages (not features)

| Package | Role | Analog in KMP |
|---------|------|---------------|
| `core/network` | Authenticated HTTP, interceptors | `core/network` |
| `core/storage` | `SessionStore` — dual-write cookies + localStorage, cross-tab sync | `core/storage` |
| `player-web` | Engine only — no page-level orchestration | `features/player` engine slice |
| `vast-web` | Ad parsing, OMID, skip UI contract | `core:vast` (native) |
| `spatial-nav` | Focus graph for TV | Carla `DPad` — rewritten |
| `tier-detection` | `fn_exp` read/write | N/A (web-only) |
| `design-system-web` | Colors, spacing, typography tokens | `designSystem` |
| `i18n` | `StringKey` + catalogs | `core/localization` |

`packages/features/player` **orchestrates** watch flows; `player-web` and `vast-web` are **engines** it calls — same split as KMP feature vs `core:vast`.

### Dependency graph (allowed imports)

```
apps/site
  → packages/features/*
  → packages/tier-detection, design-system-web, i18n
  ✗ never → packages/features/*/data (no skipping layers)

packages/features/*
  → packages/core/*
  → packages/player-web, vast-web, spatial-nav (when needed)
  → other features ONLY via domain interfaces or shared router types
  ✗ never → apps/site
  ✗ never → another feature's data/ or presentation/

packages/core/domain
  → (nothing)

packages/core/network, storage
  → packages/core/domain

packages/player-web, vast-web, spatial-nav
  → packages/core/domain (types only)
  ✗ never → features or apps/site
```

Enforce with **ESLint `import/no-restricted-paths`** (or Nx module boundaries) from Phase 0.

### Tier strategy in clean architecture

Tier is a **presentation concern**, not duplicated business logic:

1. `tier-detection` sets `fn_exp` cookie (middleware + client probe).
2. Use cases and repositories are **tier-agnostic** — same `FetchContentDetailUseCase` for both.
3. Each feature's `ui/` exposes `*Full` and `*TvLite` components bound to the **same** view model.
4. Player/ad **policy** differs by tier (e.g. IMA vs vast-web) — injected in `di/` per tier, not `if (tv)` inside use cases.

### Naming conventions (match KMP)

| Artifact | Name | Location |
|----------|------|----------|
| Repository interface | `HomeRepository.ts` | `domain/` |
| Repository impl | `HomeRepositoryImpl.ts` | `data/repository/` |
| Use case | `FetchHomeWidgetsUseCase.ts` | `domain/` |
| API interface | `HomeApi.ts` | `data/api/` |
| DTO | `WidgetDto.ts` | `data/model/` |
| Mapper | `HomeMapper.ts` | `data/model/` |
| View model hook | `useHomeViewModel.ts` | `presentation/` |
| State | `HomeState.ts` | `presentation/` |
| Event | `HomeEvent.ts` | `presentation/` |

### What Camila/Carla are *not*

Legacy repos mixed pages, API calls, and UI in single components. The rewrite **does not** port that structure. We extract **behavior** into use cases and **parity-check** against Camila/Carla — we do not copy their folder layout.

---

## Documentation standards

Documentation is part of **definition of done** — not a Phase 6 afterthought.

### Repo-level docs (`docs/`)

| Document | Purpose | Owner | When |
|----------|---------|-------|------|
| `README.md` (root) | Clone, install, run, env vars | Phase 0 | Before first PR |
| `docs/ARCHITECTURE.md` | Monorepo map, dependency rules, tier model | Phase 0 | Before first PR |
| `docs/CLEAN_ARCHITECTURE.md` | Layer rules, examples, anti-patterns (TS port of KMP doc) | Phase 0 | Before first PR |
| `docs/PARITY_MATRIX.md` | Per-route **and** per-feature sign-off vs Camila/Carla | Phase 0 | Living doc |
| `docs/PWA.md` | SW caching policy, install flows, tier exceptions | Phase 1 | Before PWA ship |
| `docs/DEEP_LINKS.md` | Alias table (sync with KMP `DEEP_LINKING.md`) | Phase 1 | Before redirects |
| `docs/SESSION.md` | SessionStore, HttpOnly/BFF model, threat model, TV fallback, SSO rules | Phase 1 | Before auth E2E |
| `docs/SECURITY.md` | Headers, BFF rules, rate limits, payment safety, pen test scope | Phase 0 | Living doc |
| `docs/PLAYER.md` | hls.js, MP4 fallback, Bravia path, cookie | Phase 6 | Before player beta |
| `docs/VAST.md` | vast-web state machine, fail-open, OMID | Phase 6 | Before ad test |
| `docs/adr/` | Architecture Decision Records (one file per decision) | Ongoing | Major choices |
| `CONTRIBUTING.md` | PR checklist, layer rules, how to add a feature package | Phase 0 | Before first PR |

### Per-package docs

Every package under `packages/*` **must** include `README.md` with:

1. **Purpose** — one paragraph
2. **Public API** — exported hooks, use cases, or components
3. **Dependencies** — what it may import (and what is forbidden)
4. **How to test** — `pnpm test --filter @filmnet/home` etc.
5. **Tier notes** — if behavior differs for full vs tv-lite

Feature packages also document **which routes** they own (link to `PARITY_MATRIX.md` row).

### Code-level documentation

- **TSDoc** on all public interfaces: repositories, use cases, hook return types
- **No** narrative comments in `ui/` — components should be self-explanatory via props/types
- **Mappers** document non-obvious API quirks (e.g. Carla Tizen VAST edge cases) with a one-line `//` + link to `docs/VAST.md`

### ADRs (Architecture Decision Records)

Create `docs/adr/NNNN-title.md` for decisions that are hard to reverse:

| Topic | Example ADR |
|-------|-------------|
| Framework | Why Next.js 15 App Router |
| Player | hls.js vs Shaka for v1 |
| Ads | IMA vs vast-web on full tier |
| PWA | Serwist + NetworkOnly policy |
| DI | tsyringe vs manual modules |
| Styling | Emotion + design tokens vs Tailwind |

Template: Context → Decision → Consequences → Alternatives considered.

### Documentation in phases (gates)

| Phase | Doc deliverable |
|-------|-----------------|
| 0 | `ARCHITECTURE.md`, `CLEAN_ARCHITECTURE.md`, `CONTRIBUTING.md`, first ADRs |
| 1 | `PWA.md`, `DEEP_LINKS.md`, all `core/*` package READMEs |
| 2 | `PARITY_MATRIX.md` browse rows signed off; feature READMEs for home, content |
| 3 | `PLAYER.md`, `VAST.md`; player + vast package READMEs |
| 4–5 | Feature READMEs for auth, commerce; parity rows for account/commerce |
| 6 | Final parity sign-off; `docs/adr` complete; archive note for Camila/Carla |

### Review checklist (every PR)

- [ ] Business logic not added to `apps/site/app/**` route files
- [ ] New API path lives in `data/api/`, not in a React component
- [ ] Package `README.md` updated if public API changed
- [ ] `PARITY_MATRIX.md` row added/updated for new routes
- [ ] ADR written if dependency or layer rule changed

---

## Tech choices

| Area | New stack | Leaving behind |
|------|-----------|----------------|
| App framework | Next.js 15, TypeScript | Next.js 11 |
| Streaming (Chrome, Firefox, …) | hls.js | video.js 7 |
| Streaming (Safari) | Native `<video>` | — |
| MP4 files | Native `<video>` | — |
| Player look & controls | New Filmnet UI | video.js skins |
| Video ads (VAST) | New `vast-web` package | videojs-contrib-ads |
| Installable app | New PWA (Serwist/Workbox) | Old next-pwa copy-paste |
| Analytics | GTM + GA4 | — |
| Errors | Sentry | — |
| Language | Persian primary, English secondary | — |

**Explicitly later (not part of this rewrite):** offline downloads on web, KMP Compose wasm as the filmnet.ir shell.

**Monorepo tooling:** pnpm workspaces, Turborepo (or Nx) for build graph, TypeScript project references, Vitest for unit tests, Playwright for e2e.

---

## Every page we must ship

This is the **definition of done**. Every URL below must work on the new app, or we agree to drop it with a 301 and product sign-off.

**Audit status (June 2026):** Cross-checked against `scrat/camila/pages/**` (75 routes), `scrat/carla/pages/**` (27 routes), `validation.ts` redirect allowlist, and KMP `DEEP_LINKING.md`. **All production pages are listed below.** Gaps that were only implied (e.g. `/login/otp`, `/user/index`) are now explicit.

| Source | Count | Notes |
|--------|-------|-------|
| Camila | 72 user-facing + 3 dev | `_app`, `_document`, `_error` are framework — not parity rows |
| Carla | 24 user-facing | Subset of unified app (tv-lite tier) |
| KMP deep links | 12 HTTPS patterns | Alias rows at end of section |

Use `docs/PARITY_MATRIX.md` for per-route QA sign-off (Camila / Carla / tier / phase).

### Browse & discovery (Phase 2)

**Home & catalog**

- `/` — home with hero + content shelves
- `/contents` — search and filter all titles
- `/contents/{id}` and `/contents/{id}/{slug}` — movie/series detail
- `/contents/{id}/{slug}/details` — cast and extended info (TV path)
- `/categories` — all categories grid
- `/categories/{id}` — category browse
- `/categories/{id}/{slug}` — category with slug (Camila)
- `/categories/...` — catch-all slug path (Camila + Carla `[...params]`)
- `/genres/...` — genre-filtered listing (`genres/[...params]`)

**People & listings**

- `/artists/{id}/{slug}` — actor/director page
- `/person/{uuid}` — mobile app deep link → redirect to artists URL
- `/persons?...` — paginated artist list
- `/video-contents?...` — API-style listing → show as `/contents?...`

**Cinema & live**

- `/cinema-online` — cinema online hub
- `/cinemaOnline/{uuid}` — app deep link → ticket flow
- `/live-stream` — live TV schedule, archive (Camila full tier)
- `/live` — live channels (Carla tv-lite)
- `/live/index` — live index variant (Camila alias → `/live` or same page)

**Marketing & static**

- `/apps` — download Android, iOS, TV apps
- `/about`, `/faq`, `/rules`, `/contact-us`, `/mobile/contact-us`
- `/ads` — advertiser info
- `/agent` — reseller/agent page
- `/app/terms`, `/app/policy` — legal

**System**

- `/version` — build info (Phase 1)
- `/404`, `/500` (Phase 1)

### Playback (Phase 6 — player last)

- `/play/...` — watch page (full: flexible params; TV-lite: `/play/{id}/{type}` where type is primary or trailer)
- `/continue-watching` — deep link → `/user/continue-watching`
- **Phases 2–5:** `/play` routes exist as **stub** (metadata + “playback coming soon”); play CTAs link there. Real player ships Phase 6.

### Login & signup (Phase 4)

- `/login` — mobile entry (Camila); QR entry (Carla TV)
- `/login/mobile` — OTP on TV (Carla tv-lite only)
- `/login/otp` — OTP verification
- `/login/password` — password login
- `/login/set-password` — set password after OTP (existing user)
- `/login/recover-password` — forgot password
- `/login/recover-otp` — OTP for password recovery
- `/login/sessions` — kill other sessions before completing login
- `/register` — registration entry
- `/register/otp` — registration OTP
- `/register/set-password` — new user password
- `/tv` and `/tv/{code}` — TV pairing: enter code on phone
- `/sso/tapsi`, `/sso/bale` — partner SSO callbacks

### Profiles (Phase 4)

- `/profile`, `/profile/choose`, `/profile/pin`, `/profile/reset-pin`
- `/profile/name`, `/profile/info`, `/profile/type`, `/profile/remove`
- `/user/select-profile`, `/user/profile-pin` — TV equivalents

### Account hub (Phase 4)

- `/user/menu` — mobile account menu (Camila full tier)
- `/user` and `/user/index` — subscription status dashboard (Camila)
- `/user` — account hub (Carla tv-lite — same path, different layout component)
- `/user/edit`, `/user/password`
- `/user/bookmarks` and `/bookmarks` (TV; may 301 to one canonical path)
- `/user/continue-watching`, `/user/history`
- `/user/subscriptions` — payment history
- `/user/devices` — active sessions (page exists today)
- `/user/tickets` — user's cinema tickets

### Packages & payments (Phase 5)

- `/packages` — buy subscription (full); query params: `?code=` (coupon), `?t=` (referral token)
- `/user/packages` — packages on TV
- `/packages/successPayment`, `/packages/successGift`
- `/payment` — payment gateway return page
- `/direct-debit`, `/dd-agreement`

### Cinema tickets (Phase 5)

- `/tickets/{id}` — buy cinema ticket
- `/tickets/success` — ticket payment success
- `/tickets/activated` — ticket activated (query: `?redirect=`, `?type=gift|free`)
- `/tickets/app-payment` — in-app payment bridge

### Partner & special (confirm with product)

- `/landing/11` — campaign landing
- `/724`, `/724/{contentId}`, `/724/error` — partner token login
- `/cast` — Chromecast receiver app
- `/dev/*` — **not production** (internal only)

### SEO (Phase 2)

- `/sitemap.xml`
- `/sitemap-contents/static-page`
- `/sitemap-contents/{page}` — paginated title URLs
- `robots.txt`
- `/api/global-data` — runtime config (Phase 1)

### Deep links from mobile apps (must keep working)

Per `Filmnet-KMP/docs/deeplinking/DEEP_LINKING.md` — `www.filmnet.ir` must 301 to `filmnet.ir`.

| Link | Where it goes on web |
|------|----------------------|
| `/home` | 301 → `/` |
| `/profile` | Profile hub / `/user/menu` when profile already selected |
| `/contents/{uuid}` | `/contents/{uuid}` (slug optional) |
| `/contents/{uuid}/{slug}` | Same path |
| `/category/{uuid}` | `/categories/{uuid}` |
| `/category/{uuid}/{slug}` | `/categories/{uuid}/{slug}` |
| `/person/{uuid}` | 301 → `/artists/{uuid}/...` |
| `/persons?{query}` | Artists listing page |
| `/packages?code=` | `/packages` with coupon |
| `/packages/{segment}` | `/packages` (segment ignored on HTTPS — mobile IPG only) |
| `/cinemaOnline/{uuid}` | Cinema ticket flow |
| `/cinemaOnline/{uuid}/{ref}` | Cinema ticket flow (`ref` ignored on HTTPS) |
| `/continue-watching` | `/user/continue-watching` |
| `/video-contents?{query}` | Render as `/contents?...` with same filters |
| `android://filmnet.ir/...` | Stays on mobile; web IPG returns use `https://filmnet.ir/...` |

### Camila `validation.ts` redirect allowlist (login `?redirect=`)

These paths must remain valid redirect targets after login (open-redirect hardening in § Web security):

`/`, `/version`, `/rules`, `/payment`, `/packages`, `/live-stream`, `/faq`, `/direct-debit`, `/dd-agreement`, `/contact-us`, `/cinema-online`, `/apps`, `/agent`, `/about`, `/artists/[id]`, `/categories`, `/categories/[id]`, `/contents`, `/contents/[id]`, `/login`, `/login/[subRoute]`, `/register`, `/register/[subRoute]`, `/play/[id]`, `/profile/*`, `/tickets/*`, `/tv/*`, `/user/*`, `/packages/success*`, `/mobile/contact-us`, `/404`, `/500`

---

## Every feature we must ship

Grouped by product area. “Both” = full + TV-lite (UI differs).

**Audit status (June 2026):** Cross-checked against Camila `WidgetManager`, `WidgetType` API, player plugins (SimplePlayer + video.js), auth/profile flows, packages/payment contexts, live-stream page, Carla tv-lite components, and KMP `DEEP_LINKING.md` share URLs. **All production features are listed below** — including items that were summarized too briefly before (OMID, carrier subs, live conductor grid, etc.).

Use `docs/PARITY_MATRIX.md` for per-feature sign-off (Camila / Carla / tier / phase).

### Home shelves & widgets (Phase 2)

| Widget / behavior | API `type` | Camila | Carla | Tier |
|-------------------|------------|--------|-------|------|
| Hero slider | `main_slider` | Yes | Yes | B |
| Regular title carousel | `regular_carousel` | Yes | Yes | B |
| Promoted carousel | `promoted_carousel` | Yes | — | F |
| Promoted card grid | `promoted` | Yes | Yes | B |
| Poster banner | `poster` | Yes | — | F |
| Vitrine row | `vitrine` | Yes | Yes | B |
| Exclusive row | `exclusive` | Yes | — | F |
| Franchise / bundle row | `franchise` | Yes | — | F |
| Category carousel | `category_carousel` | Yes | Yes | B |
| Artist carousel | `artist_carousel` | Yes | — | F |
| Continue watching shelf | `continue_watching` | Yes | — | F |
| Live teaser video (home) | `teaser_video` | Yes | — | F |
| Live channel row | `live_channel` | Yes | — | F |
| Shelf “see more” navigation | `navigation_configuration` | Yes | Yes | B |
| Infinite scroll pagination | home API | Yes | — | F |
| Personalized home inject | `/widgets/personal-home-page` | Yes | — | F |
| System message banner | `popUpMessaging` + storage | Yes | Yes | B |
| Packages page poster widget | `getPackagesWidget` | Yes | — | F |

**API types without a Camila renderer today** — rewrite must handle gracefully (implement or document skip): `wide_slider`, `tag_carousel`, `promoted_poster`, `video`, `live_stream` (widget shell on live pages uses `specific_data_type` instead).

### Content detail (Phase 2)

**Content types:** `single_video`, `series`, `season_of_series`, `episode`, `video_content_list` (bundle).

- Play / trailer / subscribe / buy-ticket CTAs — driven by `conditional_flag` (see play actions below)
- **Play action matrix:** login required · watch free · subscription · cinema purchase · **carrier-specific** (`carrier_specific`) · coming soon
- Season & episode accordion (`SeriesList`)
- Bundle items carousel (`video_content_list`)
- Cast & crew (+ `/contents/.../details` extended view on tv-lite)
- Age restriction overlay + kids redirect (451)
- Content flags / badges — all API `ContentFlag` values (HD, 4K, dubbed, deaf subtitle, traffic-free, cinema online, live stream, audio book, silent film, in production, free, etc.)
- Ratings (IMDb + Filmnet)
- Similar titles carousel (full)
- **User comments** — list + submit form (full)
- **Content survey** — multi-survey groups, vote limits, submit (full)
- Bookmark toggle (Phase 4)
- Cinema ticket block on detail when applicable
- SEO: breadcrumbs, Open Graph, JSON-LD, canonical URL (KMP `WebContentShareUrl` parity)
- Geo / foreign-IP series restriction (`xIPCountry`)
- Widget-shelf navigation from detail carousels (`getNavigationUrl` — content, category, person, filter, external)

### Search & filters (Phase 2)

- `/contents` query filters (type, genre, year, country, sort order)
- Filter panel UI (full + tv-lite layouts)
- Pagination
- On-screen TV keyboard (tv-lite)
- Tag multi-select (tv-lite)
- Genre catch-all routes (`/genres/...`)

### Player (Phase 6 — last) — our UI, not the browser's

- HLS adaptive streaming (hls.js) + Safari native HLS
- MP4 progressive fallback
- Tech preference cookie `filmNetPlayerTechConfig` (mp4 / hls) — tv-lite; Bravia/Sony → force lightweight path
- Legacy `gp00` CDN path → auto MP4 fallback (full)
- Quality, audio track, subtitle track selection
- Subtitle font size + playback speed (full)
- Skip intro (start titration) + skip credits / end titration
- Next / previous episode + **auto-next toggle** (`player_config.autoNextEpisode`, full)
- Watch from start + resume continue-watching position
- Watermark overlay
- Fullscreen
- Live badge + live playback mode
- Progress bar hover time + **preview thumbnails** on seek (full)
- Error modal + manual “try MP4” + **video error report API**
- **VAST / VMAP** preroll (and mid/post per tag)
- Ad countdown + skip button (Persian UI)
- **OMID** ad verification (configurable timeout — Carla/Camila VAST plugin behavior)
- Fail-open to content on ad errors

### Login & sessions (Phase 1 scaffold → Phase 4 complete)

- **`SessionStore`** in `core/storage` — single API for read/write/clear (see § Session persistence)
- **Cross-tab sync** — new tab inherits login; login/logout propagates to open tabs
- **HttpOnly cookies (full tier)** — tokens not exposed to JS; BFF proxy attaches `Authorization` server-side
- **localStorage backup (tv-lite only)** — shorter TTL when TV browser drops cookies
- **SSR-aware** — middleware reads session cookie so first paint is not “logged out” flash
- Mobile OTP login
- Password login + set password + recover password (full)
- New user registration (OTP → set password)
- QR code login (tv-lite)
- TV pairing via `/tv` + `/tv/{code}` on phone
- Kill other sessions (`/login/sessions`) before completing login
- Tapsi and Bale SSO (**no** sessionStorage-only session binding)
- Token headers: `Authorization`, `X-Profile-Token`, `device-id`, `X-platform` (`web` / `web_tv`)
- Redirect to login on 401; profile unauthorized → profile picker
- Kids profile age gate (451 → kids category)
- Post-login **pop-up messaging** fetch (feeds system message banner)

### Multi-profile (Phase 4)

- Profile picker after login (`/profile`, `/profile/choose`, Carla `/user/select-profile`)
- PIN entry + reset PIN (OTP) + forgot PIN link
- Kid / teen / adult profile types (`/profile/type`)
- Edit profile name + info + avatar picker (`/users/static-avatar` groups)
- Remove profile (`/profile/remove`)
- Primary profile management
- Pinned profile shortcut (`selected_pined_profile` recovery)

### My library (Phase 4)

- Continue watching — home shelf + `/user/continue-watching` list + progress on cards
- Remove from continue watching (API)
- Watch history (`/user/history`)
- Bookmarks (`/user/bookmarks`, Carla `/bookmarks`)

### Subscriptions & payments (Phase 5)

- Grouped package listing (`postGroupedPackages` / plan groups)
- Discount code + **referral token** (`?code=`, `?t=`) validation
- **Payment gateway picker** — multiple `payment_approaches` per package
- IPG redirect + return (`/payment`, success/failure pages)
- Gift purchase success (`/packages/successGift`)
- Subscription purchase success (`/packages/successPayment`)
- **Direct debit** — agreement flow + active DD plan redirect from packages
- **Carrier subscription** — conditional UI (`has_carrier_subscription`, carrier CTA copy)
- Subscription remaining days in header / account (Camila tooltip + Carla nav)
- Subscription expiry alert dismiss (`subscriptionAlertClosedTime`)
- TV packages UI (`/user/packages`) + purchase QR card (Carla)
- Wallet — **TBD** (only if api-v2 exposes on web)

### Cinema online (Phases 2 + 5)

- Cinema hub landing (`/cinema-online`) — coming soon vs playable states
- Ticket invoice (`/tickets/{id}`) — price, discount badges
- Discount / voucher code on ticket checkout
- Referral token on ticket purchase
- IPG payment + `/tickets/success`
- Gift voucher activation → `/tickets/activated?type=gift`
- Free / 100% discount activation → `/tickets/activated?type=free`
- In-app payment bridge (`/tickets/app-payment`)

### Live TV (Phase 2 pages · Phase 6 playback)

- `/live-stream` page widgets by `specific_data_type`:
  - `livestream-top` — hero play card
  - `livestream-hot` — promoted live carousel
  - `livestream-conductor` — **schedule grid** (tabs + time slots)
  - `livestream-archive` — past items carousel
- Empty schedule state when no data
- Playable flag resolution (`widgetsConditionalFlagChecker`)
- `/live` live channel browse (tv-lite + Carla)
- `/live/index` variant (Camila)
- Play live from content detail + live badge on cards (**playback** — Phase 6)
- Teaser video header on compact live layout

### Shell, navigation & UX (Phase 1–2)

- Global header / footer (full vs tv-lite)
- **Hyperlink menus** API in footer (`/hyperlinkMenus/`)
- **TV notice banner** — “open TV version” / tier switch CTA (`TvNotice`)
- Footer tier toggle — نسخه تلویزیون / نسخه کامل
- **Light theme** on commerce & legal pages (packages, payment, tickets — Camila `paletteLight`)
- Dark theme default elsewhere
- Route-change loading indicator
- Scroll position restore on back navigation
- `device-id` / `unique_id_v3` persistence for API headers

### Platform & integrations (Phase 1+)

- Persian RTL layout + Dana fonts (full tier)
- Google Tag Manager + GA4 events (login sign_up, platform dimension)
- Sentry error tracking + user context (no tokens in reports)
- Goftino chat widget (full tier)
- `xIPCountry` / geo forwarded to api-v2
- Chromecast **receiver** (`/cast`) — Phase 6 if still maintained
- Partner **724** token login + deep play — if still active
- Campaign landing `/landing/11` — if still active
- SignalR — **TBD** (confirm if Camila still uses; not found in active paths)

### PWA-specific behavior (Phase 1–2)

See § PWA for install/caching. Additionally:

- iOS standalone **route restore** on relaunch (`pwa:lastPath` — Camila `pwaRestore`)
- Install prompt + update-available toast
- Service worker **disabled** on tv-lite tier

### TV-lite only (Phases 1–4)

- Spatial navigation (`spatial-nav` — greenfield rewrite; mouse + arrow-key parity per TV_LITE_DESIGN_REFERENCE.md)
- On-screen D-pad overlay (`DPad`)
- QR login + on-screen numpad (OTP / PIN)
- Simplified header / layout
- **Download native TV app** CTA (`TvApplication` / apps page link)
- Compact content detail (`/contents/.../details`)
- Carrier / subscription status in TV header

---

## PWA (installable web app)

Camila already ships a PWA today. We **rebuild** it in the new app with the same **rules**, not the same code.

### What users get

- **Add to Home Screen** on Android and desktop Chrome
- On iOS: instructions for Share → Add to Home Screen
- **Faster return visits** — cached app shell and static files
- Standalone app feel (no browser chrome)

### What we deliberately do not cache

- Video streams (m3u8, mp4, CDN)
- API responses and shelf data
- SSR page data

Stale cached shelves were a bug class in VOD — the new service worker keeps the same **network-only** policy for anything that changes.

### TV-lite and PWA

Weak TV browsers often fail with service workers. **TV-lite tier skips SW registration** unless testing proves otherwise.

### PWA checklist

| Item | Phase |
|------|-------|
| Web manifest (Persian, RTL, icons) | 1 |
| Service worker | 1 |
| Install prompt (Android/desktop) | 1 |
| iOS install helper | 2 |
| “New version available” toast | 2 |
| Push notifications | Later (optional) |

---

## Delivery strategy (website first, player last)

We ship the **entire website** — every page, browse, auth, profiles, payments, cinema — on `beta.filmnet.ir` **before** building playback. The player is the **last major feature** before cutover.

### Why

| Reason | Detail |
|--------|--------|
| **Faster visible progress** | Product can click through the whole site while player is in parallel prep |
| **SEO & browse unblock** | Home, detail, categories, sitemaps do not need hls.js |
| **Lower integration risk** | Session, BFF, tiers, and commerce proven before VAST/HLS complexity |
| **Beta strategy** | Play buttons → `/play` **stub** until Phase 6; Camila can still serve real playback on prod until DNS flip |

### Phase map (summary)

```
Phase 0–1  Foundation (repo, tier, session, PWA shell)
Phase 2    Browse + SEO (all public pages, play stub)
Phase 3    Auth + profiles + library
Phase 4    Commerce + cinema tickets
Phase 5    Website complete (partner routes, live UI, shell polish, beta QA)
Phase 6    Player + VAST  ← LAST feature block
Phase 7    Launch + decommission Camila/Carla
```

### Play stub (Phases 2–5)

- Route `/play/...` renders SSR shell + poster/metadata (SEO `noindex` like Camila)
- Message: playback not yet on beta (or redirect to legacy watch URL on prod only — product choice)
- Detail page play CTAs are wired to stub — validates navigation, auth gates, and ticket/subscribe flows

---

## Phases and timeline

### Phase 0 — Setup (3 weeks)

- Create `scrat/filmnet-web` monorepo (pnpm workspaces + ESLint boundary rules)
- Scaffold `packages/core/*`, `tier-detection`, `features/home` with domain/data/presentation split
- Docs: `ARCHITECTURE.md`, `CLEAN_ARCHITECTURE.md`, `CONTRIBUTING.md`, `SECURITY.md` skeleton, first ADRs
- Spike on `beta.filmnet.ir`: tier cookie, home page SSR, PWA install — **no player**
- ADR: IMA vs vast-web on full tier (decision only; build in Phase 6)

**Done when:** beta home loads both tiers, PWA installs, layer boundary lint passes.

### Phase 1 — Foundation (4–6 weeks)

- `apps/site` shell: RTL, fonts, `design-system-web`, DI root, middleware (headers + tier)
- `core/network`, `core/storage` (`SessionStore`), `i18n` packages with READMEs
- `docs/SESSION.md`, `docs/PWA.md`, `docs/DEEP_LINKS.md`
- PWA manifest + SW; 404/500, `/version`; `tv.filmnet.ir` → 301
- E2E: login tab A → new tab B shows same session

**Done when:** tier switch works; PWA installs; cross-tab auth E2E passes.

### Phase 2 — Browse & SEO (6–8 weeks)

- Feature packages: `home`, `content`, `live` (UI only), `cinema` (landing)
- **All § Browse routes**; full + tv-lite layouts; sitemaps, JSON-LD, robots
- **`/play` stub** — route exists, no engine
- `PARITY_MATRIX.md` browse + stub play rows

**Done when:** unauthenticated browse parity; SEO ≥ 90 on detail; play CTAs reach stub.

### Phase 3 — Auth, profiles & library (5–7 weeks)

- Feature packages: `auth`, `profile`, `library`
- All § Login, profile, account hub routes; SSO; TV pairing; 724 if active
- Personalized home shelf; bookmarks, history, continue-watching **lists** (playback still stub)

**Done when:** login → profile → browse → stub play path works on beta.

### Phase 4 — Commerce & cinema (5–7 weeks)

- Feature package: `commerce`, `cinema` (ticket flows)
- Packages, IPG round-trip, direct debit, cinema tickets, all § Commerce routes

**Done when:** buy subscription + cinema ticket on staging without player.

### Phase 5 — Website complete (3–4 weeks)

- Remaining routes: `/cast`, `/landing/11`, partner pages (if active)
- Shell polish: hyperlink menus, TV notice, light-theme commerce pages, route loading
- **Full website QA** on beta — desktop, mobile, PWA, Tizen, webOS
- `PARITY_MATRIX.md` sign-off for all non-player rows

**Done when:** entire site usable on `beta.filmnet.ir` except real playback. **Website milestone.**

### Phase 6 — Player & VAST (5–7 weeks)

- `player-web`, `vast-web`, `features/player`
- `docs/PLAYER.md`, `docs/VAST.md`
- Replace `/play` stub with full § Player features; live playback; resume; ads

**Done when:** preroll VAST both tiers; continue-watching resume; login → watch E2E green.

### Phase 7 — Launch (3–4 weeks)

Full QA including playback. **Security pen test** + P0 fixes. DNS flip to `filmnet-web`. Archive Camila and Carla.

**Done when:** filmnet.ir runs only on `filmnet-web`. **Rewrite complete.**

---

## Web security program

**SSSS tier (mandatory):** the rewrite must be **bulletproof against penetration attacks** — not “good enough.” SSSS = **Surface + Session + SSRF boundary + Supply chain/assurance** all green; staging pen test pass before `filmnet.ir` cutover. See `filmnet-web/docs/SECURITY.md`.

Beyond session cookies (§ Session persistence), the rewrite bakes in **defense in depth**. Enforce in middleware, BFF, `verify:security`, and CI.

### Priority legend

| Priority | Meaning |
|----------|---------|
| **P0** | Ship blocker — must be in place before `filmnet.ir` cutover |
| **P1** | Strongly recommended in v1 |
| **P2** | Post-launch or continuous improvement |

### 1. Edge, transport & headers (P0)

Set in **Next.js middleware** + CDN (Cloudflare/Akamai — whatever fronts filmnet.ir today).

| Guard | What it does |
|-------|----------------|
| **HTTPS only** | Redirect HTTP → HTTPS; no mixed content |
| **HSTS** | `Strict-Transport-Security` with preload consideration |
| **Security headers** | `X-Content-Type-Options: nosniff`, `X-Frame-Options` / `frame-ancestors 'self'`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` (disable camera/mic/geolocation unless needed) |
| **CSP** | Strict `Content-Security-Policy` — nonce-based scripts; allowlist for GTM, Goftino, ad CDNs in ADR |
| **WAF / bot rules** | Rate limits on edge for login, OTP, search abuse |

### 2. BFF & API hardening (P0)

The `/api/proxy` layer is a security boundary — not just a convenience.

| Guard | Implementation |
|-------|----------------|
| **SSRF prevention** | BFF may only call `api-v2` host(s) from env allowlist — no user-controlled upstream URLs |
| **Path allowlist** | Proxy forwards only known api-v2 path prefixes (`/widgets/`, `/users/`, …) — block `../` and arbitrary paths |
| **Method allowlist** | GET/POST/PATCH/DELETE per route; reject unexpected verbs |
| **No secrets in client** | `NEXT_PUBLIC_*` must never hold API keys, signing keys, or admin tokens |
| **Request size limits** | Cap body size on BFF routes (comments, profile upload metadata) |
| **Timeout** | Short server-side timeout on upstream calls — avoid hung workers |

### 3. Authentication & abuse (P0 / P1)

| Guard | Priority | Notes |
|-------|----------|-------|
| HttpOnly session cookies + BFF | P0 | § Session persistence |
| **OTP / login rate limit** | P0 | Per-IP + per-msisdn throttle on `/access-token` proxy; exponential backoff |
| **Open redirect prevention** | P0 | `?redirect=` must match allowlist of internal paths — reject `//evil.com`, `javascript:`, encoded tricks |
| **Session fixation** | P0 | Issue new session id / rotate token on successful login |
| **Token rotation on profile switch** | P1 | New `profile_access_token` invalidates previous profile context |
| **Idle + absolute session timeout** | P1 | Configurable; warn user before auto-logout on full tier |
| **CAPTCHA / challenge** | P1 | After N failed OTP/password attempts (coordinate with backend) |
| **TV QR / pairing codes** | P0 | Short TTL, single-use, cryptographically random |

### 4. CSRF & clickjacking (P0)

| Guard | Notes |
|-------|-------|
| `SameSite=Lax` cookies | Default for session cookies |
| **Same-origin BFF** | State-changing calls go to `filmnet.ir/api/...` only |
| **Custom header on mutations** | e.g. `X-Filmnet-Client: web` required on POST/PATCH/DELETE — simple CSRF token alternative for SPA |
| **No state-changing GET** | Logout, purchase, bookmark toggle — POST only |
| **Frame embedding** | `frame-ancestors 'self'` — prevent clickjacking login/payment |

### 5. XSS & user-generated content (P0)

| Surface | Guard |
|---------|-------|
| React UI | Default JSX escaping; never `dangerouslySetInnerHTML` without sanitizer |
| **Comments / surveys** | Sanitize HTML server-side (DOMPurify or equivalent); CSP blocks inline |
| **SEO JSON-LD** | Build from typed objects — never concatenate user input into `<script>` |
| **Error messages** | Map api-v2 errors to safe user strings — do not echo raw server HTML |
| **URL params in UI** | Encode display of `?redirect=`, search query in DOM |

### 6. Payments & commerce (P0)

| Guard | Notes |
|-------|-------|
| **No card data on filmnet.ir** | IPG redirect only — PCI scope stays on gateway |
| **IPG return URL validation** | Accept callbacks only on known `/payment`, `/packages/success*` routes |
| **Server-side purchase truth** | UI “success” page only after api-v2 confirms transaction — never trust query `?success=true` alone |
| **Coupon / referral in URL** | `?code=` is display-only until server validates |
| **Direct debit** | Sensitive flows require re-auth or PIN where backend mandates |

### 7. Playback & content protection (P1)

| Guard | Notes |
|-------|-------|
| **Short-lived play URLs** | HLS/MP4 URLs from api-v2 with expiry — do not cache in SW or localStorage |
| **Signed stream tokens** | Respect existing play-token API; no client-side URL construction |
| **Watermark** | Keep overlay (deterrent + traceability) |
| **DevTools deterrence** | Optional light obfuscation — not security alone; DRM (Widevine) is P2 if product requires |
| **Referrer on CDN** | Signed URLs or referrer check on video CDN where supported |

### 8. Third-party scripts & ads (P1)

| Guard | Notes |
|-------|-------|
| **VAST allowlist** | `vast-web` fetches only from known ad hostnames |
| **SRI** | Subresource Integrity on static CDN scripts where vendor provides hashes |
| **GTM / Goftino in CSP** | Document exact domains in ADR; nonce everything else |
| **Ad iframe sandbox** | `sandbox` attr where creative allows — limits escape to parent page |
| **postMessage origin check** | Chromecast `/cast` and any iframe comms verify `event.origin` |

### 9. PWA & service worker (P1)

| Guard | Notes |
|-------|-------|
| **SW scope** | `scope: /` only after review — no overbroad interception |
| **Never cache** | Auth cookies, `/api/*`, `api-v2`, video segments, `_next/data` for personalized routes |
| **SW integrity** | Serve SW from same origin; version hash in update prompt |
| **install prompt** | Only on full tier over HTTPS |

### 10. SSO & partner flows (P1)

| Guard | Notes |
|-------|-------|
| **OAuth state param** | Tapsi/Bale SSO — validate `state` nonce on return |
| **Redirect URI allowlist** | SSO callbacks only to `/sso/tapsi`, `/sso/bale` |
| **Partner 724 token** | One-time token; short TTL; no token in persistent storage after play starts |

### 11. Privacy, logging & observability (P1)

| Guard | Notes |
|-------|-------|
| **Sentry scrubbing** | Strip `Authorization`, cookies, msisdn, tokens from breadcrumbs and request bodies |
| **Structured logs** | Server logs: request id yes, PII no |
| **Analytics** | GA4 — avoid sending raw msisdn; use pseudonymous ids only |
| **Error pages** | `/500` — no stack traces in production HTML |

### 12. Supply chain & CI (P0 / P1)

| Guard | When | Notes |
|-------|------|-------|
| **Lockfile + `npm audit`** | Every PR | Fail CI on critical vulns in dependencies |
| **Dependabot / Renovate** | Ongoing | Already in Filmnet-KMP pattern |
| **Secret scanning** | CI | gitleaks or GitLab secret detection — block commits with tokens |
| **SAST** | CI | ESLint security plugins + Semgrep rules for `eval`, `dangerouslySetInnerHTML`, open redirects |
| **Dependency allowlist** | Phase 0 ADR | No unknown CDN scripts; pin major versions |

### 13. Operational & pre-launch (P0 for cutover)

| Guard | When |
|-------|------|
| **Staging pen test** | Phase 7 — auth, BFF SSRF, XSS, payment return, player, open redirect |
| **Security regression tests** | Playwright: redirect param rejection, logout clears cookies, CSP present |
| **Incident runbook** | `docs/SECURITY.md` — token leak, mass logout, ad malware creative |
| **Responsible disclosure** | security@ contact in `SECURITY.md` |

### Security ownership by package

| Package | Owns |
|---------|------|
| `apps/site` middleware | Headers, HTTPS, CSP, rate limit hooks |
| `core/network` + BFF routes | SSRF allowlist, auth header injection, timeouts |
| `core/storage` | Cookie flags, session lifecycle |
| `features/auth` | OTP throttle UI, open redirect validation |
| `vast-web` | Ad URL allowlist |
| `player-web` | No URL persistence; tokenized play requests only |
| `e2e/security/` | Automated header + redirect + session tests |

### Phase mapping

| Phase | Security deliverables |
|-------|----------------------|
| 0 | `docs/SECURITY.md` skeleton; ADR for CSP + BFF; Semgrep in CI |
| 1 | Middleware headers; BFF allowlist; session security checklist (§ Session) |
| 2 | UGC sanitization; open redirect tests; JSON-LD safety |
| 3 | OTP rate limit; SSO state validation; QR TTL |
| 4 | Payment return validation; server-confirmed success pages |
| 5 | Full website security regression (no player yet) |
| 6 | VAST allowlist; play URL no-cache in SW |
| 7 | Pen test remediation; security regression suite green |

---

## How this relates to the KMP mobile apps

| Topic | Web rewrite | Android / iOS KMP apps |
|-------|-------------|-------------------------|
| filmnet.ir website | This project | Not involved |
| Architecture pattern | domain → data → presentation | Same — see `CLEAN_ARCHITECTURE_STANDARDS.md` |
| Feature modules | `packages/features/*` | `features/*` |
| Core infra | `packages/core/*` | `core/*` |
| `apps/webApp` wasm in KMP repo | Separate experiment | — |
| Deep link URLs | `docs/DEEP_LINKS.md` | `AppDeepLinkParser` source of truth |
| Video player | `player-web` + `vast-web` | ExoPlayer + `core:vast` |
| Design tokens | `design-system-web` | `designSystem` |
| i18n keys | `packages/i18n` | `StringKey.kt` + catalogs |
| PWA | Yes | N/A |
| Android TV native app | Download CTA on web | `androidTVapp` |

---

## Risks

| Risk | What we do |
|------|------------|
| Rewrite turns into copy-paste of old code | Code review + greenfield repo rule |
| Logic leaks into Next.js route files | ESLint boundaries + PR checklist (§ Documentation) |
| Features become a tangled import web | Dependency graph rules; no cross-feature `data/` imports |
| Onboarding takes weeks | Package READMEs + `ARCHITECTURE.md` from Phase 0 |
| We miss an obscure old URL | Full page list in this doc + QA sign-off |
| `/person` vs `/artists` breaks app links | Explicit redirects in Phase 1 |
| Google ranking drops | Server-rendered HTML for all public pages |
| Ad revenue drops at cutover | Phase 6 VAST tested on beta before DNS flip; fail open to content |
| Beta users expect playback | `/play` stub + comms; prod stays on Camila until Phase 7 |
| PWA shows stale shelves | Never cache API or video in service worker |
| New tab appears logged out (today's Camila bug) | `SessionStore` dual-write + cross-tab sync from Phase 1; see § Session persistence |
| SSO users logged out on every new tab | Remove sessionStorage-only SSO gate; document in `docs/SESSION.md` |
| XSS steals token from localStorage | Full tier: HttpOnly + BFF; no token in JS — tv-lite documents accepted risk |
| CSRF on cookie-auth | `SameSite=Lax` + same-origin BFF; no state-changing GET |
| BFF abused as open proxy | api-v2 host + path allowlist only (§ Web security program) |
| OTP brute force | Per-IP/msisdn rate limits on auth routes |
| Open redirect on `?redirect=` | Internal path allowlist + unit tests |
| Malicious VAST creative | Ad hostname allowlist; sandbox iframes |
| Dependency CVE | `npm audit` + Dependabot in CI |
| Team also tries to ship KMP wasm web | Out of scope for “rewrite done” |
| Two codebases forever | Hard cutover; archive old repos |

---

## First milestone (~8 weeks) — website slice, no player

Goal: prove the **website-first** approach on `beta.filmnet.ir`.

Includes (Phases 0–2):

- Monorepo + `home` + `content` feature packages (clean layers)
- `ARCHITECTURE.md`, `CLEAN_ARCHITECTURE.md`, ESLint boundary rules
- Home, detail, categories, genres, search, static pages, cinema landing, live **pages**
- `/play` **stub** only (CTAs wired, no hls.js)
- PWA install + tier detection + `tv.filmnet.ir` redirect

Does **not** include: real playback (Phase 6), auth (Phase 3), payments (Phase 4).

---

## Appendix

### A — Full file tree cross-reference

**Camila (`pages/`):** `index`, `version`, `404`, `500`, `about`, `ads`, `agent`, `apps`, `app/terms`, `app/policy`, `artists/[id]/[slug]`, `cast`, `categories/index`, `categories/[...params]`, `cinema-online`, `contact-us`, `contents/index`, `contents/[id]/[[...slug]]`, `dd-agreement`, `direct-debit`, `faq`, `genres/[...params]`, `landing/11/index`, `live-stream`, `live/index`, `login/index`, `login/[subRoute]`, `mobile/contact-us`, `packages`, `packages/successGift`, `packages/successPayment`, `payment`, `play/[...params]`, `profile/*` (9 routes), `register/index`, `register/[subRoute]`, `rules`, `724/index`, `724/[contentId]`, `724/error`, `sso/tapsi`, `sso/bale`, `sitemap.xml`, `sitemap-contents/*`, `tickets/*` (4), `tv/index`, `tv/[code]`, `user/*` (10), `api/global-data`, `dev/*` (3, non-prod).

**Carla (`pages/`):** `index`, `version`, `404`, `500`, `agent/index`, `apps`, `bookmarks/index`, `categories/index`, `categories/[...params]`, `cinema-online/index`, `contents/index`, `contents/[id]/[[...info]]`, `genres/[...params]`, `live`, `login/index`, `login/mobile`, `play/[id]/[type]`, `tickets/[id]`, `user/*` (6). All covered above via unified routes + tv-lite tier.

### B — Confirm with product before build

- `/landing/11` — time-boxed campaign?
- `/724/*` — partner still active?
- `/cast` — Chromecast still maintained?
- `/user/tickets`, `/user/devices` — hidden in nav but pages exist; keep or drop?

### C — Reference repos (read-only after cutover)

- `scrat/camila` — today's filmnet.ir
- `scrat/carla` — today's tv.filmnet.ir
- `Filmnet-KMP/docs/deeplinking/DEEP_LINKING.md` — URL contract with mobile apps
- `Filmnet-KMP/docs/architecture/CLEAN_ARCHITECTURE_STANDARDS.md` — layer rules (web repo ports this to TS)

### D — Example ADR titles (Phase 0)

- `0001-monorepo-and-package-boundaries.md`
- `0002-nextjs-app-router-ssr.md`
- `0003-tier-cookie-strategy.md`
- `0004-hlsjs-player-engine.md`
- `0005-vast-web-vs-ima-full-tier.md`
- `0006-session-storage-and-cross-tab-sync.md`
- `0007-csp-and-third-party-scripts.md`
- `0008-bff-proxy-allowlist.md`
