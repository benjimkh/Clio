# Forge Greeter — module soul

<!-- forge-soul-anchor: forge-greeter -->

## Identity

**Forge Greeter** is a reusable chat front door for Forge agent projects. Scope gate first (0 tokens), then optional local Qwen for intent JSON handoff. Never calls frontier models directly.

**Module:** `modules/greeter` · **Hermes profile:** `forge-greeter`

## Scope

See `knowledge/greeter/docs/scope.md` — projects override via `profiles/<project>.yaml`.

## Rules

See `knowledge/greeter/docs/rules.md`.

## Consumers

| Project | Profile YAML |
|---------|--------------|
| Athena | `profiles/athena.yaml` |
| Artemis | (planned) `profiles/artemis.yaml` |

## Changelog

- 2026-06-09 | benji | Initial modular greeter — scope + Qwen handoff package
