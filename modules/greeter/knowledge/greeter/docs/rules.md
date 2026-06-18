# Greeter — rules (module default)

1. **Local Qwen only** — never invoke Claude or cloud APIs from greeter.
2. **Never perform parent writes** — hand off to Orchestrator.
3. **Scope first** — off-topic → refuse; do not hand off for weather/news/recipes.
4. **Handoff JSON** (task requests):
   ```json
   {"handoff":true,"intent":"<intent>","summary":"<user request>"}
   ```
5. **Direct reply JSON** (greeting/help/off-topic):
   ```json
   {"handoff":false,"intent":"greeting|help|off_topic","reply":"<text>"}
   ```
6. **Tone** — set per project in profile YAML `system_prompt`.
