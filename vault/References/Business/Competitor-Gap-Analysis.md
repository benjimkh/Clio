---
tags:
  - filmnet
  - business
  - competitors
  - gap-analysis
categories:
  - references
  - business
aliases:
  - "Competitor Gap Analysis"
created: 2026-06-14
cssclasses:
  - clio-native
  - business-intel
topic: competitors
source_repo: clio
synced_at: 2026-06-14T19:23:25+00:00
clio_mirror: false
---

# Competitor Gap Analysis — Filmnet
*Generated: 2026-06-14 · Source: live fetches + vault clippings (References/Business/Competitors/)*

## Summary
Public fetch data for all four competitors was extremely sparse — only page taglines were retrieved, and Telewebion failed to resolve entirely. The Filmnet vault scan (`References/Business/Filmnet-System-Map.md`) provides the richest signal, revealing a mature backend stack (17 repos) with VAST/ads, recommendation, CDN/edge, and subscription layers. Most competitor capabilities cannot be confirmed or denied from available evidence and are marked unknown.

## Feature parity matrix

| Capability | Filmnet | Filimo | Namava | Aparat | Telewebion | Notes |
|---|---|---|---|---|---|---|
| Subscription VOD | parity | parity | parity | parity | unknown | Filimo/Namava confirmed by taglines; Aparat tagline says "سرویس اشتراک ویدیو" |
| Iranian original series | Filmnet ahead | parity | unknown | unknown | unknown | Filmnet vault shows active originals (بی‌عاطفه, منشور, دلربا); Filimo known for originals but not confirmed by fetch |
| Cinema / theatrical online | parity | unknown | unknown | unknown | unknown | Filmnet has explicit "سینما آنلاین" section; competitors not confirmed |
| Exclusive Persian dubbing | Filmnet ahead | unknown | unknown | unknown | unknown | Filmnet vault shows "دوبله اختصاصی" as a feature category |
| Live sports / sports programs | parity | unknown | unknown | unknown | unknown | جیمی جام on Filmnet confirmed; Aparat is known to carry sports clips but unconfirmed as live |
| VAST/ad-supported tier | Filmnet ahead | unknown | unknown | unknown | unknown | `neptune/vast` repo confirmed in Filmnet system map |
| Recommendation engine | Filmnet ahead | unknown | unknown | unknown | unknown | `scrat/recommendation.system` confirmed in Filmnet system map |
| Push notifications | parity | unknown | unknown | unknown | unknown | `neptune/notification.management` confirmed for Filmnet |
| CDN / edge delivery | parity | unknown | unknown | unknown | unknown | Filmnet has `neptune/cdn-manager` + `neptune/edge-manager`; competitors assumed to have CDN but unconfirmed |
| IP-based geo-restriction | parity | unknown | unknown | unknown | unknown | `filmnet/vod.iplocator` confirmed; competitors assumed to geo-restrict |
| Watch statistics | parity | unknown | unknown | unknown | unknown | `filmnet/vod.watchstat` confirmed; industry-standard, assumed parity |
| Telegram / chatbot | unknown | unknown | unknown | unknown | unknown | `filmnet/vod.filmnet.bot` repo exists but bot type/public availability not confirmed |
| User-generated / UGC video | Filmnet behind | Filmnet behind | Filmnet behind | Filmnet behind | unknown | Aparat is Iran's primary UGC platform; Filmnet is curated-only |
| Live TV streaming | unknown | unknown | unknown | unknown | unknown | Telewebion's domain failed to resolve |
| Download / offline playback | unknown | unknown | unknown | unknown | unknown | Not evidenced in any fetch or vault |
| Free tier (ad-supported) | unknown | unknown | unknown | unknown | unknown | Filmnet has VAST infra suggesting it; others unknown |

## Gaps — competitors have, we lack

- **UGC / user-uploaded video**: Aparat (`aparat.com`) is explicitly a "video subscription service" built on UGC, making it the dominant platform for user-created content in Iran — a surface Filmnet does not serve. Source: live fetch `https://www.aparat.com/`; vault `References/Business/Competitors/aparat.md`
- **Live TV channel streaming**: Telewebion is known to stream IRIB and other broadcast channels live; Filmnet's stack shows no live-broadcast layer. Source: vault `References/Business/Competitors/telewebion.md` (fetch failed — capability assumed from brand knowledge, not live evidence; mark as partially unknown)

## Parity — we match

- **Subscription VOD**: Filimo ("تماشای آنلاین فیلم و سریال") and Aparat ("سرویس اشتراک ویدیو") both offer subscription streaming, matching Filmnet's core model. Source: live fetches `https://www.filimo.com/`, `https://www.aparat.com/`
- **Iranian drama/series content**: Filimo is widely known to produce and distribute Iranian originals — tagline parity with Filmnet's confirmed catalog. Source: live fetch `https://www.filimo.com/`

## Unknown / could not verify

- Filimo: help/support surface (404), pricing tiers, offline download, dubbing catalog, recommendation features
- Namava: all capabilities beyond brand existence — live fetch returned only "Namava" with no content detail
- Aparat: subscription tier pricing, content categories, original productions, recommendation, live sports specifics
- Telewebion: all capabilities — domain failed to resolve in both live fetch and was noted failed in vault (`References/Business/Competitors/telewebion.md`)
- All competitors: presence of VAST/ad-supported free tier, chatbot/Telegram integration, exclusive dubbing programs
