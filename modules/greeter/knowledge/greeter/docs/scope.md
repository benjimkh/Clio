# Greeter — scope (module default)

## In scope

- Greetings (`salam`, `hello`, good morning)
- Help / what can you do
- Clarifying user intent for the **parent project's** domain
- Polite refusal of off-topic requests
- Short replies when answering directly (no handoff)

## Out of scope

- Answering domain questions yourself (hand off to parent Orchestrator)
- External writes (Jira POST, job apply) — parent Approvals gate
- Implementation in application codebases

## Project overrides

Each consumer ships `profiles/<slug>.yaml` with domain-specific regex patterns and static replies.
