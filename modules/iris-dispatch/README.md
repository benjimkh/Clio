# forge-iris-dispatch

Process **[Iris] fleet dispatch** kanban tasks on domain agent boards. Tier-1 claim/complete/archive via Hermes CLI; tier-2 execution via Hermes chat (invoked by per-agent worker).

Fleet overview: [../../docs/IRIS.md](../../docs/IRIS.md)

## Install

```bash
pip install -e file:modules/iris-dispatch
```

**Consumers:** Athena, Clio, Metis, Artemis, Seshat (any registry agent that receives Iris dispatches). Iris itself uses `archive` only.

Add to agent `requirements.txt`:

```text
-e file:modules/iris-dispatch
```

## Per-agent integration

Each consumer ships a thin wrapper:

```text
<Agent>/src/integrations/iris_dispatch_worker.py
```

Calls `forge_iris_dispatch.runner.run_dispatch_worker()` with the agent's Hermes profile slug.

Wire at the **end** of tier-1 cron (after cache/sync, before return):

```python
from src.integrations.iris_dispatch_worker import process_iris_dispatches

stats["iris_dispatch"] = process_iris_dispatches()
```

| Agent | Cron entrypoint |
|-------|-----------------|
| Athena | `src/jobs/hourly.py` |
| Clio | `src/jobs/doc_sync.py` |
| Metis | `src/integrations/hermes_bi.py` |
| Artemis | `src/jobs/scan.py` |
| Seshat | `src/jobs/scan_inbox.py` |

Iris additionally runs all domain workers from `fleet_dispatch_workers.py` on its own hourly when `IRIS_DISPATCH_RUN_WORKERS_ON_HOURLY=true`.

## Task detection

`is_dispatch_work_task(task)` returns true when:

1. **`[Iris]` title** or body `source=iris:fleet_dispatch` (`is_iris_dispatch_task`), **or**
2. **Legacy dispatch:** assignee ∈ `{greeter, orchestrator, sync}`, title contains dispatch keywords (`dispatch`, `smoke`, `ticket`, …) or `created_by=user`, and title is **not** a pipeline prefix.

Pipeline prefixes (never dispatch work): `Hourly sync:`, `Sync docs:`, `Fleet poll:`, `Fleet dispatch:`, etc. — see `markers.PIPELINE_TITLE_PREFIXES`.

## Execution loop

`process_iris_dispatch_tasks()`:

1. List open tasks on the agent board
2. Filter with `is_dispatch_work_task`, status `ready` (or reclaimable `running`)
3. `kanban claim` → **running**
4. Build message via `build_execute_message()` → Hermes chat (`source=iris_dispatch`)
5. `kanban complete` → **done**
6. On timeout/failure: `kanban reclaim` → back to **ready**

Env: `IRIS_DISPATCH_PROCESS_ENABLED` · `IRIS_DISPATCH_MAX_TASKS` (per agent `.env`)

## Archive (Iris hourly)

`archive_stale_dispatch_tasks(tasks, after_days=7)`:

- Filters `is_dispatch_work_task` + status `done` / `complete`
- Skips pipeline tasks and already-`archived` cards
- Uses `completed_at` (fallback `updated_at` / `created_at`)
- Batches `hermes kanban archive <ids>` per agent board

Called from Iris `fleet_board_stats(archive_stale=True)` — not from domain agent crons.

Set `IRIS_DISPATCH_ARCHIVE_AFTER_DAYS=0` on Iris to disable.

## Package layout

```text
forge_iris_dispatch/
  markers.py      # [Iris] prefix, body format, is_dispatch_work_task
  ops.py          # process_iris_dispatch_tasks, build_execute_message
  runner.py       # run_dispatch_worker — wires CLI + Hermes chat
  kanban_cli.py   # claim, complete, reclaim, archive
  archive.py      # archive_stale_dispatch_tasks
```

## Hermes CLI surface

```bash
hermes -p <agent> kanban --board <agent> claim <task_id>
hermes -p <agent> kanban --board <agent> complete <task_id>
hermes -p <agent> kanban --board <agent> reclaim <task_id>
hermes -p <agent> kanban --board <agent> archive <task_id> [...]
```

## Tests

```bash
cd modules/iris-dispatch
python -m unittest discover -s tests
```

- `test_ops.py` — markers, claim/complete loop
- `test_archive.py` — stale date filtering, pipeline exclusion

## Iris-side markers (not in this package)

Iris repo adds approve/wake/reconcile:

- `dispatch_markers.py` — same marker constants, used at create time
- `dispatch_wake.py` — optional chat wake on approve
- `dispatch_reconcile.py` — fleet kanban poll → `iris.db`
- `dispatch_archive.py` — thin import of `archive_stale_dispatch_tasks`

Keep marker format in sync with `markers.py` here.
