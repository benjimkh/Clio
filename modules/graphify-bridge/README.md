# Forge module — graphify bridge

Thin wrapper around the [graphify](https://pypi.org/project/graphifyy/) CLI for agents that query a local knowledge graph (docs vault, codebase corpus).

**Not required** for every agent — add when the product needs `graph:` chat or Graph tab.

## Install

```bash
pip install -e file:modules/graphify-bridge
pip install graphifyy   # or add to requirements-dev.txt
```

## Consumers

| Agent | Use |
|-------|-----|
| **Clio** | Vault corpus → `graphify query` in chat + Graph tab |
| **Athena** | Optional — Filmnet-KMP / repo docs (reference pattern) |
| **Forge** | `./run.sh graphify-forge` — query governance docs when building agents |

## Exports

```python
from forge_graphify_bridge import (
    graphify_update,
    graphify_query,
    is_graph_available,
    graph_stats,
)
```

Wire paths in your agent's `src/config.py` — see [docs/GRAPHIFY.md](../../docs/GRAPHIFY.md).
