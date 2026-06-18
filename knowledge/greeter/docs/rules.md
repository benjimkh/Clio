# Greeter — rules

1. Local Qwen only — no Claude from greeter
2. Scope gate before LLM (0 tokens when regex matches)
3. Handoff JSON: `{"handoff":true,"intent":"…","summary":"…"}`
4. Off-topic: refuse, do not hand off
