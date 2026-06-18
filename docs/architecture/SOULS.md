# Soul governance

From Athena `docs/SOUL_GOVERNANCE.md` — applies to all Forge agents.

## Layout

```
knowledge/
  <project>/soul.md       # index only (< 35 lines)
  */docs/*.md             # scope, rules, routing, intents
  prompts/*.md            # LLM system prompts (loaded by code)
skills/
  <name>/SKILL.md         # index (< 28 lines body)
  <name>/docs/*.md         # procedures
```

## Rules

- **Souls + skills = index + links** — never long inline prose
- **Prompts in `knowledge/prompts/`** — not Python/YAML strings
- **Hermes SOUL.md** — project soul only; sub-agents are pointers (not blockquoted)
- **Changelog:** max 2 lines in soul files
- Target soul **< 2.8k chars** · skill body **< 1.8k chars**

## Validation

```bash
./run.sh souls    # Athena scripts/check_souls.py
```

## Greeter tone

| Agent | Default language |
|-------|------------------|
| Anna | Farsi (C1) |
| Athena | Finglish / English ops |
| Artemis | English job hunt |
| Metis | English + Finglish BI |
