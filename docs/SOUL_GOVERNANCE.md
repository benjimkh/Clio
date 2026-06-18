# Soul & skill governance

Copy of Forge pattern — keep **index files lean**. Doc hub: [README.md](README.md) · keywords: [KEYWORDS.md](KEYWORDS.md).

## Limits (`./run.sh souls`)

| File | Max |
|------|-----|
| `knowledge/*/soul.md` | 35 lines / 2800 chars |
| `skills/*/SKILL.md` body | 28 lines / 1800 chars |
| Changelog per soul | 2 lines |

## Layout

```
knowledge/{agent}/soul.md     # index
knowledge/{agent}/docs/       # scope, rules, agents
knowledge/prompts/*.md        # LLM prompts
skills/{name}/SKILL.md        # index + link table
skills/{name}/docs/           # procedures
```

## Prompts

Use `load_prompt()` from `src/integrations/prompt_loader.py` — never long strings in `.py`.

## See also

- [../AGENTS.md](../AGENTS.md) — non-negotiables and commands
- [HERMES.md](HERMES.md) — profile `clio`, modules
- [../../Forge/docs/SOULS.md](../../Forge/docs/SOULS.md) — Forge parent pattern
- [../../Forge/docs/AGENT_TEMPLATE.md](../../Forge/docs/AGENT_TEMPLATE.md) — layout limits
