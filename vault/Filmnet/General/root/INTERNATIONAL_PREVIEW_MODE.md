---
tags:
  - filmnet
  - general
aliases:
  - "INTERNATIONAL PREVIEW MODE"
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: root
source_repo: filmnet-kmp
source_path: docs/product/INTERNATIONAL_PREVIEW_MODE.md
source_sha: fc6bf21f3df7b355efd756b4bbd2689670cf1e9e2e3cf3c80c69f75c6b29f5ff
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# International Preview Mode — stakeholder pack

## PDF (CTO / stakeholders)

**[Filmnet_International_Preview_Mode.pdf](./Filmnet_International_Preview_Mode.pdf)**

Covers product intent, geo gate mechanism, persistence, localization, KMP architecture, platform parity, and iOS simulator screenshots.

## Regenerate

```bash
# Capture fresh screenshots from booted iOS simulator (optional), then:
/tmp/graphify-env/bin/python3 docs/product/generate_international_mode_pdf.py
```

Screenshots live in [`international-mode-assets/`](./international-mode-assets/).

## Screenshot index

| File | Screen |
|------|--------|
| `02-region-picker-or-location.png` | Region picker (first launch) |
| `06-catalog-home.png` | International catalog home (Austria / German UI) |
| `03-detail-page.png` | Title detail (hero + metadata + trailer) |
| `01-catalog-home.png` | Catalog home (Spain / Spanish UI) |
