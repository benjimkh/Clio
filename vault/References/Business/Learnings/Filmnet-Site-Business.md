---
tags:
  - filmnet
  - business
  - filmnet
  - business
  - site-crawl
categories:
  - references
  - business
aliases:
  - "Filmnet.ir business baseline (crawl)"
created: 2026-06-14
cssclasses:
  - clio-native
  - business-intel
topic: filmnet-site
source_repo: clio
synced_at: 2026-06-14T19:29:20+00:00
clio_mirror: false
---

## Business model (inferred from public site)
Filmnet operates a hybrid monetization model with at minimum two confirmed revenue surfaces: (1) **SVOD subscription** with gift/discount codes (tier details not exposed publicly), and (2) **transactional per-ticket cinema-online** at a flat 150,000 Tomans per title. No advertising inventory (VAST, ad-break markers, sponsor slots) is detectable in public HTML — AVOD cannot be confirmed or ruled out.

## Revenue surfaces visible

| Surface | Evidence | Source URL |
|---|---|---|
| SVOD subscription | خرید اشتراک nav link; `/packages` page with code-entry field | `filmnet.ir/packages` |
| Cinema Online per-ticket (150,000 تومان) | خرید بلیت CTA on each cinema-online title | `filmnet.ir/cinema-online` |
| Gift/discount codes | ثبت کد input on packages page | `filmnet.ir/packages` |
| App distribution | Footer app-download links (platform unspecified) | `filmnet.ir` (footer) |
| Advertising (B2B) | تبلیغات footer link present | `filmnet.ir` (footer) |

## Content positioning

| Pillar | Evidence |
|---|---|
| **Iranian originals** (اختصاصی فیلم‌نت) | Dedicated category on `/categories`; series بی عاطفه, منشور, دلربا featured on home |
| **Cinema Online** | Same-day/near-day Iranian theatrical releases; dedicated section and page |
| **Exclusive dubbing** (دوبله اختصاصی) | Dedicated shelf on home and category; foreign titles (US, UK, Norway, India) dubbed into Persian |
| **Sports** (ورزش) | جیمی جام live/sports series on home (89% rating); live broadcast category exists |
| **Kids & youth** | کودک و نوجوان, انیمیشن, آکادمی زبان کودک categories on `/categories` |
| **International content** | Korean, Turkish, Hindi, Anime dedicated categories |
| **Festival/prestige** | Oscar, Cannes, Golden Globe, Venice, Berlinale categories |
| **Non-fiction** | Wildlife, Cooking, TEDx, Masterclass, Reality/Talk show categories |

Content is primarily Iranian (domestic production labeled 1400–1405 SH / Iranian calendar); international content arrives via exclusive dubbing or Persian subtitle.

## Operational notes for product

**Treat as confirmed (visible in public HTML):**
- Cinema-online per-ticket price: 150,000 Tomans
- 8-hour watch window post-ticket purchase
- 3-device simultaneous stream for cinema-online
- SDH Persian subtitle availability on cinema-online titles
- Support phone + email + hours (packages page)
- Company legal name: شرکت پارس فیلم‌نت

**Needs Filmnet-KB / backend / authenticated session to confirm:**
- SVOD tier names, prices, billing cycle
- Whether a free/AVOD tier exists
- Login/registration flow and social-auth options
- Player capabilities (quality selection, download, chromecast)
- Live broadcast schedule and paywall model
- Per-title purchase (TVOD) outside cinema-online
- Parental controls / profile switching
- Payment methods accepted
