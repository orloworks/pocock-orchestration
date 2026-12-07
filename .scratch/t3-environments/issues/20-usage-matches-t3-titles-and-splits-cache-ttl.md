# 20: `usage` finds a Claude T3 session by its title, and prices cache writes by lifetime

Status: needs-triage
Category: bug
Blocked by: None
Weight: Small. One executable in `skills/autopilot/bin/` and its test.
Decisions: None
Stage: 1, token efficiency. Measurement only.

## Parent

`.scratch/t3-environments/spec.md`, **Token efficiency (draft amendment, 2026-12-06)**. Found by ticket 14's pilot (see its `## Comments`).

## What to build

Two gaps seen measuring ticket 14's 73 Claude sessions:

- `usage ID` exits 2 for every Claude builder and its TDD worker, because the builder quotes the worker's result in its own text. That is ticket 15's documented limit, but it hit every chain, not an edge case, so each session had to be measured with `--session`. T3 writes the delegate's title, which carries the assignment ID, as the session's first `customTitle` record. When the first-turn and result-key rules leave more than one session, prefer the one whose title starts with the ID.
- `cache_write` is one number, but the price depends on its lifetime: Opus 5.5 charges $5 per million for a 5-minute write and $8 for a 1-hour write. Claude logs split it (`cache_creation.ephemeral_5m_input_tokens` and `ephemeral_1h_input_tokens`). Report both. Codex logs no split, so its value is absent, not zero.

## Files

`skills/autopilot/bin/usage`, `tests/test_usage.py`, `tests/fixtures/usage/`.

## Acceptance criteria

- [ ] A synthetic Claude builder that quotes its TDD worker's result resolves to the builder by its title. The worker's ID resolves to the worker.
- [ ] The Claude output reports 5-minute and 1-hour cache writes, summing to `cache_write`. Codex reports both as absent.
- [ ] Each new exit path has a one-line message and a test (CLAUDE.md).
