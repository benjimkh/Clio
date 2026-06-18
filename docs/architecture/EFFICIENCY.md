# Efficiency & token policy

Rules shared by Athena, Artemis, and future agents.

## Golden rules

| Layer | LLM? | Notes |
|-------|------|-------|
| Cron / launchd | **Never** | Python, httpx, cache JSON |
| Dashboard read | **Never** | Serve cache |
| List / filter / status | **Prefer cache** | Qwen optional for summarize |
| Analyze / draft / create | **Claude** | Budget cap + approvals |

## Claude escalation

- Set `CLAUDE_MAX_BUDGET_USD` per call (default 1.5–2.0)
- Pipeline steps: separate budget in `config/pipeline.yaml` (~0.5/step)
- Record usage in `data/cache/token_usage.json` via `token_usage.py`
- Show chips in dashboard header

## Local layer (optional)

- LM Studio + Qwen 9B for greeter / cheap routing
- Start in **background** on app launch — never block dashboard boot
- If offline: static fallback replies, 0 cloud cost

## Chat scope gate

Before Claude, run `chat_scope.py`:

- Refuse off-topic in **one static message** (0 tokens)
- Filmnet agents: Jira/Sentry only
- Artemis: job hunt only
- Anna: calendar/email/tasks

## Approvals

`REQUIRE_APPROVAL_FOR_*=true` for:

- Jira POST
- Email send
- Job application submit
- Any external side effect

Queue JSON in `data/approvals/`; dashboard Approvals tab.

## Cache layout

```
data/cache/     ← JSON snapshots (dashboard reads)
data/audit/     ← actions.jsonl, launch.log, dashboard.pid
data/approvals/ ← pending drafts
data/digests/   ← markdown reports
```

## Audit log

Append-only `data/audit/actions.jsonl`:

```json
{"ts": "…", "action": "job_scan", "matched": 18}
```

Powers Agents tab "last active".

## Cron

- install via `scripts/install_launchd.sh`
- Log to `data/audit/*.log`
- Morning open-dashboard plist optional (Artemis/Hermes pattern)
