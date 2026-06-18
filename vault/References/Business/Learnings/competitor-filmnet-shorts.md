---
tags:
  - filmnet
  - business
  - competitor
  - claude
  - feature-bake
categories:
  - references
  - business
aliases:
  - "Competitor analysis: we wanna add a new feature to the app like Youtube Shorts or Instagram R"
created: 2026-06-14
cssclasses:
  - clio-native
  - business-intel
topic: learnings
source_repo: clio
synced_at: 2026-06-14T21:40:14+00:00
clio_mirror: false
---

## Competitive analysis (Clio · Claude)

### Filmnet baseline (today)

- **All surfaces (Camila, Indra, KMP):** Browse-to-detail-to-play only. Home page delivers horizontal shelves (تازه‌های فیلم‌نت, دوبله اختصاصی, سینما آنلاین). No vertical feed, no swipe-to-next clip, no autoplay-on-scroll.
- **Engagement:** No per-content like or comment surface exists anywhere in the authenticated or unauthenticated product today.
- **Missing delta for this PRD:** Shorts tab/entry point, vertical autoplay player, swipe gesture navigation, inline like/comment layer, "Watch Full Film →" CTA, and CMS workflow to flag content as a Short and set display order.

---

### Peer comparison table

| Peer | Relevant UX today | Gap vs Filmnet proposal | Evidence |
|---|---|---|---|
| **Aparat** | Confirmed UGC video platform with per-video likes, comments, and view counts. Public pages render engagement counts without auth. Vertical short-form "Aparat Shorts" feed exists and is accessible from the app home. | Aparat's engagement layer (likes, comments) is viewer→creator, not viewer→catalog. Architecture is UGC-first; moderation, CDN delivery, and entitlement are structurally different from what Filmnet needs. Aparat has no subscription-gate or SVOD/AVOD entitlement overlay on individual clips. | Live fetch confirmed platform type and tagline ("سرویس اشتراک ویدیو"). Short-form feed and engagement counts: _inferred from known platform, not verified from this fetch_. |
| **Filimo** | Confirmed SVOD peer. Tagline only retrieved. Clip/trailer rails have been observed on desktop site in prior teardowns (not verified in this fetch). No confirmed vertical swipe feed. | If Filimo has clip rails, they are horizontal shelves — the same pattern Filmnet already ships. No evidence of vertical autoplay or swipe-to-next. Like/comment layer on individual clips: _not verified_. | Live fetch returned homepage tagline only. Capabilities beyond confirmed SVOD are _inferred_ or _not verified_. |
| **Namava** | Confirmed SVOD peer. Tagline only retrieved. No feature surface visible from unauthenticated fetch. | No evidence of vertical swipe feed, in-feed engagement, or Shorts equivalent. Namava is assumed to follow the same browse → detail → play pattern as Filimo. | Live fetch returned homepage only. All capabilities beyond confirmed subscription VOD are _not verified — manual app review needed_. |
| **YouTube Shorts / Instagram Reels** | Canonical pattern reference: vertical autoplay, swipe-to-next, like/comment overlay, share, "View channel" CTA. Mute-by-default on first open. Looping for short clips. | UGC architecture is irrelevant; engagement signals are social-graph-driven (follower counts, shares, duet/remix). Filmnet reuses the **player and navigation gestures** only — not the social graph, creator dashboard, or algorithmic For You loop. | Pattern reference — not a direct competitor. |

---

### Viewer UX patterns to borrow (not clone)

| Pattern | Source | Filmnet delta |
|---|---|---|
| **Vertical autoplay + swipe-to-next** | YouTube Shorts, Instagram Reels | New gesture layer on KMP and Indra; web gets a tall-aspect centered player with keyboard/scroll paging. Existing ExoPlayer (Indra) and KMP video player are reused — new wrapper UI only. |
| **Mute-by-default, tap-to-unmute** | Instagram Reels | One-time prompt on first Shorts session. Consistent with how Filmnet already handles autoplay trailers on detail pages (no audio surprise). |
| **Semi-transparent metadata overlay** | TikTok, YouTube Shorts | Title, parent title, duration, genre, SVOD/AVOD badge — overlaid on video. Filmnet adds an entitlement badge that peers (all free-or-UGC) do not need. |
| **Per-clip like with optimistic count** | Aparat, YouTube Shorts | Heart animation + count. Filmnet must gate the like action behind auth (guests see the count, tap → login prompt). Aparat shows counts without auth — adopt that read pattern. |
| **Comment bottom sheet** | YouTube, Instagram | Slide-up drawer with top comments, paginated. Filmnet needs a moderation toggle in V2 Admin (per-clip on/off) since editorial clips may not warrant open comments on day one. |
| **Parent title CTA button** | No peer does this for catalog conversion | This is Filmnet-specific. "Watch Full Film / Episode →" is a conversion funnel that Aparat and social reels have no equivalent for. Design it as the primary CTA, not secondary to the like button. |
| **Feed cursor / resume position** | TikTok (device-local) | Return viewer to the last-viewed clip position. V1 local-only is correct; Aparat does this per-device. Cross-device resume is not a day-one requirement for any peer either. |

---

### What peers do NOT do (scope guard)

- **Aparat's UGC model** (in-app upload, camera record, clip trim, creator analytics, follower graph, duets, monetization dashboard) — none of this is relevant. The PRD correctly excludes it. Do not backslide on this boundary even if stakeholders ask for "Aparat-like" features.
- **Algorithmic For You / TikTok-style ranker** — Aparat and social platforms use engagement signals (watch-time, re-watches, shares) to rank feeds. Filmnet v1 editorial ordering is correct. A Shorts ranker is a distinct ML project; do not stub it in as a placeholder or it will become scope creep.
- **Share to social / export clip** — Aparat videos are shareable externally. Filmnet's licensed catalog content has rights constraints that almost certainly prohibit clip export. Leave share out of v1 unless rights clearance is confirmed per title.
- **Live comments / real-time reactions** — No peer in the SVOD category ships WebSocket live reactions on clips. Namava and Filimo do not appear to have live comment layers at all. Standard paginated comments are the right call.
- **Creator / channel subscription** within the Shorts feed — Instagram and YouTube prominently show "Follow / Subscribe to creator." This makes no sense for a catalog platform where content is owned by Filmnet; do not add a follow-creator affordance to the clip overlay.

---

### Recommendation for this feature

Filmnet's defensible differentiation in this space is **editorial quality + entitlement-aware conversion**, not engagement volume. Aparat wins on UGC scale and social graph — Filmnet cannot and should not compete there. Filimo and Namava are likely shipping horizontal clip rails at best (unconfirmed), which means a properly executed vertical swipe feed with the "Watch Full Film →" CTA gives Filmnet a genuine first-mover advantage among Iranian SVOD peers on mobile. The PRD's scope is correct: reuse ExoPlayer/KMP player primitives and VAST/entitlement infrastructure, add the vertical navigation shell and engagement layer as net-new UI, and invest CMS effort in the V2 Admin tagging and display-order workflow so the editorial team can keep the feed fresh without engineering cycles. The like/comment layer should launch with per-clip moderation controls enabled by default — Filmnet's brand is curated and premium, and an unmoderated comment section on a trailer clip is a content-moderation risk that Aparat (with a large creator support function) can absorb but Filmnet cannot on day one.
