**Iris fleet commands** (0 LLM):

**Fleet knowledge**
- `fleet roster` — who each domain agent is
- `tell me about athena` · `who handles sentry?` · `fleet capabilities`

**Status & overview**
- `fleet status` · `who's online` · `overview`
- `athena status` · `metis kanban`

**Kanban**
- `fleet kanban` · `list fleet`
- `clio kanban` — tasks on one agent board

**Dispatch** (queues approval → Approvals tab)
- `assign athena greeter: Fix Sentry triage`
- `auto dispatch sentry is noisy`
- `force assign athena greeter: Hotfix` — bypass approval

**Brief & relay**
- `fleet brief` · `what's broken in prod`
- `athena relay` · `relay metis`

**Digest**
- `fleet digest` · `./run.sh sync-daily`

**Notifications**
- macOS alert when dispatch is queued (workflows + chat) · `./run.sh notify-test`

**Agents**
- `list agents` · `sync fleet` · `./run.sh sync-hourly`

General in-scope chat routes to Hermes when enabled.
