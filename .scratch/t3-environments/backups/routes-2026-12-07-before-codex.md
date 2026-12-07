# Autopilot machine defaults

| Role | Primary harness and model | Availability fallback |
|---|---|---|
| Planner, heavy-review, arbiter | claude claude-opus-5-5 | codex gpt-6.2-astra reasoningEffort=high |
| independent code review | claude claude-sonnet-5-5 | codex gpt-6.2-astra reasoningEffort=high |
| Builder, fixer | codex gpt-6.2-sol reasoningEffort=medium | claude claude-sonnet-5-5 |
| TDD worker | claude claude-sonnet-5-5 | codex gpt-6.2-sol reasoningEffort=medium |
| Triage | codex gpt-6.2-sol reasoningEffort=medium | claude claude-sonnet-5-5 |
| Retrospective | claude claude-sonnet-5-5 | codex gpt-6.2-sol reasoningEffort=medium |
| Small read-only tasks | codex gpt-6-luna reasoningEffort=low | claude claude-haiku-5-5 |
| CI gate | claude claude-haiku-5-5 environment=5b275e2a-666a-4f6a-b9ee-41fb940d101e (agents) project=mcp:7cf0c14d-340c-4d43-9a48-8e5dece3edd0 | where the lead runs (this Mac) |

Builder and fixer attempt three uses codex gpt-6.2-astra reasoningEffort=high with claude claude-opus-5-5 as availability fallback. Use harness defaults for unspecified options.
