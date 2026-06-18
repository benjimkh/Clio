# Forge module — Greeter

Reusable chat front door: **scope gate** (regex, 0 tokens) + **Qwen handoff** (intent JSON).

## Install (library)

```bash
cd ~/Desktop/Develop/HERMES/Athena   # or any consumer
pip install -e ../modules/greeter
```

## Hermes profile (dev harness only)

`forge-greeter` appears in `hermes profile list` for **module testing** — not how Athena/Artemis/Metis run greeter in production (Python + LM Studio + `profiles/<slug>/`). See [../../docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md).

```bash
./scripts/hermes-install.sh
forge-greeter chat
```

## Use in a new project

1. Copy `modules/greeter/profiles/_template/` → `modules/greeter/profiles/<slug>/` for a new greeter profile.
2. Or author `profiles/<your-project>/` manually — shipped: `anna`, `athena`, `artemis`, `metis`
2. Wire `src/agents/greeter.py` like Athena's thin wrapper
3. Symlink or copy `knowledge/greeter/docs/` for soul governance
4. `./run.sh module-sync` in consumer project

## Layout

```
forge_greeter/     Python package
profiles/          Per-project scope + system prompt
knowledge/         Souls + docs
skills/            Hermes/Cursor skill
scripts/           hermes-install, module-sync
```

## Registry

Clio uses profile `modules/greeter/profiles/clio/`.
