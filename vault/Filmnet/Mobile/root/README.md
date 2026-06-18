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
topic: root
source_repo: filmnet-kmp
source_path: docs/README.md
source_sha: 33d6597c4984eaf175afd9c194504a1b0adaf433afc7470ac2cc1daf17cc971d
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Filmnet documentation

**Start here (humans & agents):** [DEVELOPMENT_GUIDELINES.md](../DEVELOPMENT_GUIDELINES.md)

**Agents:** [development/AI_AGENTS.md](development/AI_AGENTS.md) · [development/AGENTS_TEAM.md](development/AGENTS_TEAM.md) · [.cursor/skills/](../.cursor/skills/README.md)

---

## Directory map

```
docs/
├── README.md                 ← you are here
├── agents.md                 ← short pointer to agent docs
├── BUILD_STATUS.md           ← build commands / platform status
├── standards/                ← mandatory coding & quality rules
├── development/              ← platform guides, Jira, agents, distribution
├── architecture/             ← MVVM, modules, ViewModels
├── testing/                  ← TEST_PLAN, QA scenarios, per-feature tests
├── guides/                   ← topical how-tos (pagination, …)
├── ios/                      ← iOS-specific supplements (RTL, XCUITest)
├── localization/  theme/     ← module guides
├── player/  imagecache/      ← feature modules
├── deeplinking/  network/  validation/
├── features/  product/       ← handoffs & product notes
├── kb/                       ← client ownership & scope
├── examples/                 ← code templates
└── archive/                  ← historical / proposals (not active)
```

Repo root also has: [CLAUDE.md](../CLAUDE.md) (Claude Code) · [.cursor/skills/](../.cursor/skills/) · [.cursor/agents/](../.cursor/agents/)

---

## Mandatory for agents

1. [DEVELOPMENT_GUIDELINES.md](../DEVELOPMENT_GUIDELINES.md)
2. [development/AI_AGENTS.md](development/AI_AGENTS.md)
3. [.cursor/skills/README.md](../.cursor/skills/README.md)
4. [development/AGENTS_TEAM.md](development/AGENTS_TEAM.md)
5. [standards/CODING_STANDARDS.md](standards/CODING_STANDARDS.md)
6. [standards/DESIGN_SYSTEM_ENFORCEMENT.md](standards/DESIGN_SYSTEM_ENFORCEMENT.md)
7. [standards/IOS_PERFORMANCE_RULES.md](standards/IOS_PERFORMANCE_RULES.md) (iOS UI)

---

## Quick links

| Need | Go to |
|------|--------|
| Android Compose | [development/ANDROID_MOBILE_GUIDE.md](development/ANDROID_MOBILE_GUIDE.md) |
| iOS SwiftUI | [development/IOS_DEVELOPMENT.md](development/IOS_DEVELOPMENT.md) |
| Clean architecture | [architecture/CLEAN_ARCHITECTURE_STANDARDS.md](architecture/CLEAN_ARCHITECTURE_STANDARDS.md) |
| Localization | [localization/LOCALIZATION_GUIDE.md](localization/LOCALIZATION_GUIDE.md) |
| Deep links | [deeplinking/DEEP_LINKING.md](deeplinking/DEEP_LINKING.md) |
| UI test plan | [testing/TEST_PLAN.md](testing/TEST_PLAN.md) |
| QA scenarios | [testing/QA_UI_TEST_SCENARIOS.md](testing/QA_UI_TEST_SCENARIOS.md) |
| Pagination | [guides/pagination/](guides/pagination/) |
| Detekt / hooks | [standards/DETEKT_GUIDE.md](standards/DETEKT_GUIDE.md) |
| Client scope | [kb/CLIENT_APPS.md](kb/CLIENT_APPS.md) |

---

## Folder indexes

- [standards/](standards/README.md) — coding, Detekt, design system, iOS performance
- [development/](development/README.md) — Android, iOS, agents, Jira, distribution
- [architecture/](architecture/README.md) — layers and modules
- [testing/](testing/README.md) — test plans and sector docs
- [guides/](guides/README.md) — pagination and other topics
- [ios/](ios/README.md) — RTL, XCUITest setup
- [archive/](archive/README.md) — outdated milestone docs (do not extend)

---

*Last updated: 2026-06-02*
