---
tags:
  - filmnet
  - business
  - filmnet
  - ux
  - site-crawl
categories:
  - references
  - business
aliases:
  - "Filmnet.ir UX baseline (crawl)"
created: 2026-06-14
cssclasses:
  - clio-native
  - business-intel
topic: filmnet-site
source_repo: clio
synced_at: 2026-06-14T19:29:20+00:00
clio_mirror: false
---

## Summary
Filmnet.ir (فیلم‌نت) is an Iranian on-demand streaming platform operated by Pars Filmnet (شرکت پارس فیلم‌نت). Unauthenticated visitors can browse the full content catalogue, view content detail cards with ratings/runtime/genre, and access a separate cinema-online ticketing surface. Subscription purchase and playback require authentication; those flows are not visible from public HTML.

## Navigation & entry
**Top nav:** فیلم (Film) · سریال (Series) · دسته‌بندی (Categories) · خرید اشتراک (Buy Subscription)  
**Footer links:** اپلیکیشن‌ها · پرسش‌های متداول (FAQ) · تماس با ما (Contact) · درباره فیلم‌نت (About) · قوانین و مقررات (Terms) · تبلیغات (Advertise) · شبکه‌های اجتماعی (Social) · دریافت اپلیکیشن (App Download)  
**Auth entry:** Not visible in fetched HTML — login/register CTAs are SPA-rendered or absent on shell.  
**Support contact (packages page):** 021-58172000 · contact@filmnet.ir

## Home & discovery
Home renders multiple labeled content shelves (all visible in shell HTML, no JS required for card metadata):

| Shelf label | Content type |
|---|---|
| (unnamed hero) | Featured series: بی عاطفه, جیمی جام, منشور, دلربا, بیست و یک |
| سینما آنلاین | Iranian day-of-cinema films (آدم فروش, بچه مردم, احمد, های کپی, موسی کلیم‌الله) |
| دوبله اختصاصی | Exclusively dubbed foreign content |
| تازه‌های فیلم‌نت | Mixed new arrivals (film + series) |

Each card exposes: title · year · country · genre tags · runtime (films) · percentage rating · season/episode count (series) · badge labels (e.g. سینما آنلاین, دوبله اختصاصی).

Search entry is present on the catalog page (`/contents`); not confirmed on home from fetched HTML.

## Content detail & playback (public)
- Director credit visible on cinema-online detail cards (public, pre-auth).
- Synopsis text rendered on cinema-online page without login.
- SDH subtitle badge (زیرنویس: فارسی ویژه ناشنوایان) visible publicly on cinema-online titles.
- Playback UI, episode list, and post-auth player: **SPA — not visible in fetched HTML**.

## Packages & monetization (visible)
**Cinema Online (per-ticket)** — fully described publicly:
- Price: **150,000 تومان** per title (source: `/cinema-online`)
- 8-hour viewing window after ticket purchase
- Simultaneous playback on **3 devices**
- Framing: "از سینما جا موندی؟" — targets users who missed theatrical run

**SVOD subscription (`/packages`):**
- Page exists with discount/gift-code entry field
- Support hours shown (Sat–Tue 9:00–01:00; Wed–Fri 24/7)
- **Package names, tiers, and prices are NOT in fetched HTML** — rendered by SPA after JS load

## Profiles & account (public hints)
- Gift-code / discount-code input field present on packages page (unauthenticated access confirmed).
- No profile menu, avatar, or account indicators visible in public shell HTML.

## Known gaps / SPA limits
- Subscription package names, prices, and tier structure: **unknown — SPA-only**
- Login / register modal or page: **unknown — not in shell HTML**
- Post-auth player UI, DRM, resolution options: **unknown**
- Live broadcast (پخش زنده) functionality and schedule: **unknown**
- Whether AVOD/free tier exists (ad-supported): **unknown — no ad slots or VAST hints in fetched HTML**
- Search results page behavior and filter implementation: **unknown — SPA**
- Mobile app feature parity vs web: **not crawled**
