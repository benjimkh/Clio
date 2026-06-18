# Clio — skills

Slash-only (`disable-model-invocation: true`). **SKILL.md = index** — detail in `docs/`.

| Skill | Docs |
|-------|------|
| `clio-greeter` | `docs/module.md` |
| `clio-orchestrator` | `docs/routing.md` |

## Disabled (do not load in this workspace)

- Other agents: `athena-*`, `artemis-*`, `anna-*`, `metis-*`
- `filmnet-kmp-core` (unless this agent owns Filmnet implementation)
- `forge-*` (Forge repo only)

```bash
./scripts/sync-skills.sh   # symlinks + hermes-sync (re-applies slim)
./run.sh hermes-slim
./run.sh hermes-efficiency
```

Portal bundled skills **disabled**. [../Forge/docs/HERMES_SKILLS_TOOLS.md](../Forge/docs/HERMES_SKILLS_TOOLS.md)

Governance: `docs/SOUL_GOVERNANCE.md`
