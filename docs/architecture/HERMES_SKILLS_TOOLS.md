# Hermes skills & tools — per-agent efficiency

Keep **Clio skills only** + **minimal toolsets** so Qwen 9B context fits and tokens don't burn on portal bloat.

Diagram: [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md) · Token policy: [EFFICIENCY.md](EFFICIENCY.md)

---

## Golden rules

| Rule | Why |
|------|-----|
| **Bundled portal skills OFF** | ~70 skills blow context; use `skills opt-out --remove` |
| **Only `forge/<slug>/` skills enabled** | Synced from repo `skills/` via `hermes-sync` |
| **3–4 tools max** (ops agents) | `skills` + `memory` + `terminal` (+ `cronjob` if tier-2) |
| **Never enable** `web`, `browser`, `delegation`, `todo` on ops profiles | Dashboard Python handles ops |
| **Re-slim after** `setup --portal` or `hermes update` | Portal re-seeds defaults |

---

## Per-agent tool profile

Config: [config/hermes-tool-profiles.yaml](../config/hermes-tool-profiles.yaml)

| Profile | Tools enabled | Gateway extra |
|---------|---------------|---------------|
| **athena** | skills, memory, terminal | messaging (if `--gateway`) |
| **metis** | skills, memory, terminal, cronjob | messaging |
| **artemis** | skills, memory, terminal, cronjob | messaging |
| **default** (new agent) | skills, memory, terminal | — |

**Disabled always:** web, browser, file, code_execution, vision, delegation, todo, session_search, clarify, computer_use, image_gen, tts, …

---

## Per-agent Clio skills (canonical)

Synced from repo — **all enabled**, nothing else.

| Agent | Count | Skills |
|-------|-------|--------|
| **athena** | 6 | greeter, orchestrator, chat, jira-sync, sentry-triage, filmnet-jira |
| **metis** | 5 | greeter, orchestrator, chat, bi-sync, kpi-brief |
| **artemis** | 12 | greeter, orchestrator, chat, job-search, pipeline, resume, apply, … |

Author in `skills/<name>/` → `./run.sh hermes-sync`. Hermes must **not** load other agents' skills (see each `skills/README.md` disabled list).

---

## Commands

```bash
# Slim profile (from Clio repo)
./run.sh hermes-slim

# With Telegram/Discord messaging tool
./scripts/hermes/slim-hermes-profile.sh clio --gateway

# After portal setup or hermes update
./run.sh hermes-slim && ./run.sh hermes-sync

# Verify Clio Hermes efficiency
./run.sh hermes-efficiency
```

---

## What each tool does (keep / drop)

| Tool | Athena | Metis | Artemis | Notes |
|------|--------|-------|---------|-------|
| **skills** | ✓ | ✓ | ✓ | Slash skills, skill_manage |
| **memory** | ✓ | ✓ | ✓ | MEMORY.md / USER.md |
| **terminal** | ✓ | ✓ | ✓ | Run `./run.sh sync`, project scripts |
| **cronjob** | — | ✓ | ✓ | Tier-2 NL cron only |
| **messaging** | gateway | gateway | gateway | `--gateway` flag only |
| web / browser | ✗ | ✗ | ✗ | Use dashboard + Python cache |
| delegation | ✗ | ✗ | ✗ | Python orchestrator instead |
| todo | ✗ | ✗ | ✗ | Kanban CLI / dashboard |
| file / vision | ✗ | ✗ | ✗ | Not needed for ops chat |

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| *Context length exceeded* | `./run.sh hermes-slim` + confirm `0 builtin` in `hermes -p <slug> skills list` |
| 72 builtin skills enabled | `hermes -p <slug> skills opt-out --remove --yes` |
| web/browser enabled | `./run.sh hermes-slim` |
| Wrong skills after sync | `./run.sh hermes-sync` then re-slim |

---

## Install hook

`install-hermes-profile.sh` runs slim automatically. `hermes-install` in each agent repo should always end with slim + sync.
