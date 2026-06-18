# Clio — LLM runtime

**Clio is not the Cursor IDE agent.** Users talk to Clio via the **dashboard**, **Hermes `clio` chat**, or **Consult/Ops** — those paths call Clio's own pipeline and models. Cursor (Composer / Auto) is only for **developing** Clio's codebase.

## Runtime models

| Tier | Task | Model | Route examples |
| --- | --- | --- | --- |
| **1** | Vault facts, routing, cron | **0 LLM** | `codebase_features`, `product_kb`, `teams_query`, sync |
| **2** | Consult PRD, strategy synth, Ops Q&A | **Qwen 9B** (LM Studio) | `consult_feature_bake`, `consult_synth`, `query_synth` |
| **2** | Backend clone deep analysis | **Qwen 14B** (LM Studio) | `backend_repo_analyze` · `./run.sh 14b-load` |
| **3** | Competitor rebuild, site crawl, clarify, gap fill | **Claude** (budgeted) | `competitor-scan`, `feature_clarify_claude`, `gap_fill_claude` |

Enforcement: `src/integrations/model_routing.py` · token chips: `src/integrations/token_usage.py` (Qwen 9B · Qwen 14B · Claude Sonnet).

## Rules

1. **Tier-1 first** — repo features, ownership, scans → vault; no LLM when tier-1 suffices.
2. **9B for product writing** — PRDs and consult answers synthesize on **9B + retrieval**, not 14B.
3. **14B for code** — clone analysis and `Code-analyzed features` only when vault is thin.
4. **Claude is budgeted** — competitor vault rebuild, Filmnet.ir crawl, optional clarify; not the default chat brain.
5. **Never confuse identities** — prompts say "You are Clio"; they do not mean Cursor, ChatGPT, or the dev assistant.

## Commands

```bash
./run.sh 14b-load              # ensure 14B in LM Studio
./run.sh backend-analyze <repo>
./run.sh competitor-scan       # Claude tier-3
./run.sh filmnet-site-scan     # Claude tier-3
```

## Related

- [scope.md](scope.md) · [rules.md](rules.md)
- [Clio-PM-Excellence-Plan](../../../vault/References/Business/Clio-PM-Excellence-Plan.md)
- [HERMES.md](../../../docs/HERMES.md)
