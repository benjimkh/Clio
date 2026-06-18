# LLM system prompts

One file per prompt. Load via `src/integrations/prompt_loader.py`.

**Vault convert translation** uses the **Iris stack** ([../../../Iris/knowledge/iris/docs/fleet.md](../../../Iris/knowledge/iris/docs/fleet.md)):
- Farsi → **PersianMind** (`persianmind-v1.0`) first, then **TranslateGemma** fallback
- Arabic / other scripts → TranslateGemma first
- Prompts: `vault-convert-translate-persianmind*.md` · Qwen 14B only as last-resort fallback

```python
from src.integrations.prompt_loader import load_prompt
SYSTEM = load_prompt("vault-convert-translate-persianmind.md")
```

Greeter prompt lives in `Forge/modules/greeter/profiles/clio/prompts/`.
