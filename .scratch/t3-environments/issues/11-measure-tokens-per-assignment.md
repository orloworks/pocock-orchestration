# 11: Measure observed tokens per assignment, and baseline the Mac pilot chains

Status: ready-for-agent
Category: enhancement
Blocked by: None
Weight: Standard. Adds an executable in `skills/autopilot/bin/` whose numbers decide whether ticket 12 stays.
Decisions: None
Stage: 1, token efficiency. Measurement only: no brief, route or gate changes.

## Parent

`.scratch/t3-environments/spec.md`, **Token efficiency (draft amendment, 2026-12-06)**

## What to build

A read-only host command, `skills/autopilot/bin/usage ASSIGNMENT_ID`, that finds this machine's provider session started by that assignment and prints one JSON line with its observed usage. The spec's amendment is the contract; quote it in the brief:

> Record observed provider usage per assignment from the provider's own session log on the machine that ran it. … Report uncached input, cache reads, cache writes, output and reasoning output separately. Report a counter the provider does not log as absent, never as zero.

Facts checked on 2026-12-06 (key names only, no content read):

- T3 `t3_thread_read` run records carry `providerInstanceId`, `model`, `executedModel`, timestamps and `runCount`. They carry no token fields.
- Codex: `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` has `token_count` events whose `info.total_token_usage` is cumulative (`input_tokens`, `cached_input_tokens`, `cache_write_input_tokens`, `output_tokens`, `reasoning_output_tokens`). Use the last event. `info` can be null.
- Claude: `~/.claude/projects/<dir>/<session>.jsonl` has `message.usage` (`input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`), repeated once per content entry of the same `message.id` (23 rows for 11 messages in the pilot TDD session). Deduplicate by `message.id`, or the count roughly doubles. Reasoning output is absent.
- Match the session whose **first user prompt** contains the assignment ID. The lead's session also contains the ID (it wrote the brief), so a plain grep over-counts.

Corrections found while building (2026-12-06, key names and counts only):

- Codex's first user message is injected environment context, so the match uses the whole first turn: all user text before the first usage record. A Codex native subagent rollout copies its parent's history (`session_meta` carries `forked_from_id` and `subagent_history_start_ordinal`); the match skips the copied rows.
- The first-turn match alone is ambiguous on the real pilot: a builder brief names its nested TDD worker's ID, and a lead's first prompt can name every worker's ID. When more than one session matches, the one whose assistant text returns a result with that `assignment_id` wins.
- Claude does log reasoning: `message.usage.output_tokens_details.thinking_tokens`. It is summed, or `absent` when a counted message lacks it. Client-generated `<synthetic>` messages are skipped. In-process subagent transcripts (`<session>/subagents/*.jsonl`) are sessions of their own.
- Codex logs `cache_write_input_tokens` as `0` in every event seen (1,695 events, 208 sessions). The baseline treats Codex cache writes as unmeasured, not as a measured zero.
- Automatic matching assumes the worker's log is on this machine. A match also prints `candidates`, every session whose first turn names the ID, so a crashed attempt or a retry can be charged too. `usage --session FILE` measures one named session (a remote worker's copied log, a crash, a retry, or any ambiguous match) and exits 2 when the file holds no usage record of its provider.

## Files

`skills/autopilot/bin/usage` (new), `tests/test_usage.py` (new, with small fixture logs under `tests/fixtures/usage/`), this ticket's `## Comments` for the baseline table.

## Acceptance criteria

- [ ] `usage` prints `provider`, `model`, `session_file`, and `uncached_input`, `cache_read`, `cache_write`, `output` and `reasoning_output`, each an integer or the string `absent`. Codex's uncached input is `input_tokens − cached_input_tokens`.
- [ ] It also prints the session's first-turn cache write and cache read, apart from the totals, so the fixed cost of starting a session is visible. For Codex, it copies the last `rate_limits` object as observed quota when present, or prints `absent`.
- [ ] It exits nonzero with one line saying why when no session or more than one session starts with the ID. Each exit path has a test (CLAUDE.md). It never prints log content.
- [ ] Tests cover a Codex fixture, a Claude fixture with repeated `message.id`, a lead log that mentions the ID later (not matched), a null `info`, and an absent counter.
- [ ] The baseline table in `## Comments`: each accepted 2026-12-05 Mac chain (focused rerun and bidirectional pilot) per role, plus turns (`runCount`), tool calls, retries and `check-result` rejections from the T3 thread and the ticket 05 report. Lead tokens are listed separately as the lead session's total over the pilot window, labeled as not attributable per role. Each chain also shows its session count, which sessions isolation requires (reviewer, TDD/builder split) and which are optional, and where a provider switch started a cold cache.
- [ ] `tests/test_usage.py` is green. The table states the n and that the chains are not a controlled comparison.
