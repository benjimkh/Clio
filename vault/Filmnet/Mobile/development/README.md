---
tags:
  - filmnet
  - mobile
aliases:
  - "README"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/README.md
source_sha: 77e65dd12ea8d6a255ff85d6c15af6716bcab2eaacea47517737c9db378bdc07
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Development guides

Detailed platform and workflow docs extracted from the root **[DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md)** hub. Nothing was removed — only relocated for easier navigation.

| Guide | Contents |
|--------|----------|
| [ANDROID_MOBILE_GUIDE.md](./ANDROID_MOBILE_GUIDE.md) | Compose layering, design system, loading UI, home images, checkout, force update, profile/billing screens, widget navigation, appendix (Coil flags, image hints) |
| [HOME_TABLET_LAYOUT.md](./HOME_TABLET_LAYOUT.md) | Device-gated tablet home: `LayoutMode`, shelf density, centered column, Continue Watching grid |
| [IOS_DEVELOPMENT.md](./IOS_DEVELOPMENT.md) | SwiftUI, ViewModel wrappers, design system bridge, framework rebuild, performance/RTL links |
| [MOBILE_DISTRIBUTION.md](./MOBILE_DISTRIBUTION.md) | Release builds, `distribute-mobile.sh`, outputs, signing |
| [ANALYTICS_EVENTS.md](./ANALYTICS_EVENTS.md) | Legacy Android analytics: Firebase + AdTrace events, params, call sites (Filmnet Old reference) |
| [AI_AGENTS.md](./AI_AGENTS.md) | Mandatory rules, task checklist, anti-patterns, how to cite docs |
| [.cursor/skills/README.md](../../.cursor/skills/README.md) | **Skills** — one SKILL.md per workflow; run `scripts/sync-agent-skills.sh` for Claude |
| [AGENTS_TEAM.md](./AGENTS_TEAM.md) | Skills vs subagents; Cursor vs Claude Code |
| [AGENT_WORKFLOWS.md](./AGENT_WORKFLOWS.md) | Index of skills (not duplicate procedures) |

**Also see:** [docs/README.md](../README.md) (full tree) · [standards/](../standards/) · [testing/](../testing/) · [agents.md](../agents.md)
