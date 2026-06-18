# Forge module — Hermes bridge

Library worker (not a Hermes product profile). Dashboard → `hermes chat -q` + smart local/Hermes routing. See [../../docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md).

## Install

```bash
pip install -e ../modules/hermes-bridge
```

## Consumers

Athena, Artemis, Metis — `src/integrations/hermes_chat.py` + `chat_routing.py`
