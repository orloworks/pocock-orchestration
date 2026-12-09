# 11: Measure observed tokens per assignment, and baseline the Mac pilot chains

Status: resolved (code d81b00d; baseline table in ## Comments, 2026-12-06)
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

## Comments

### 2026-12-06 — Baseline: the accepted 2026-12-05 Mac chains

Measured with the merged `skills/autopilot/bin/usage` (by ID, then `--session` on every candidate), T3 run records (`runCount`, executed model; no message text read) and the ticket 05 report. Tool calls are counted from each session log (Codex `function_call`/`custom_tool_call`, Claude `tool_use`; a forked child's copied rows skipped). **n = 2 accepted chains, one per route. They differ in lead model, worker placement and brief version, so they are not a controlled comparison**; they are a starting point, not an arm. Codex `cache_write` is a logged `0` in every Codex row and is shown as unmeasured. `0` elsewhere is a logged zero; a counter the log lacks is `absent`. No character counts are used.

**Chain A: focused rerun (Codex lead, all Codex `gpt-6.2-sol` workers)**

| Role | Session | uncached_input | cache_read | cache_write | output | reasoning_output | 1st-turn write / read | quota | T3 runs | tool calls | retries | check-result rejections |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TDD worker (native child, forked) | A-tdd | 4,349 | 139,520 | unmeasured | 611 | 44 | unmeasured / 32,640 | present | no T3 thread (one subagent item in the builder thread) | 3 | 0 | 0 |
| Builder | A-build | 13,275 | 430,208 | unmeasured | 3,030 | 45 | unmeasured / 23,168 | present | 1 | 12 (9 exec, 3 agent) | 0 | 0 |
| Independent reviewer | A-review | 30,462 | 84,864 | unmeasured | 1,293 | 0 | unmeasured / 0 | present | 1 | 3 | 0 | 0 |
| **Accepted attempt, workers** | 3 sessions | **48,086** | **654,592** | unmeasured | **4,934** | **89** | | | | **18** | | **0** |
| Retry: builder (`mac-pilot-format-rerun-writer-20261205`, result `blocked`) | A-rbuild | 36,923 | 446,080 | unmeasured | 2,977 | 179 | unmeasured / 0 | present | not read | 13 | charged to A | 0 (passed the format checker) |
| Retry: TDD worker (native child, not forked, **`gpt-6.2-astra`**) | A-rtdd | 25,395 | 148,480 | unmeasured | 999 | 97 | unmeasured / 0 | present | no T3 thread | 6 | charged to A | 0 |
| **Chain A workers incl. retry** | 5 sessions | **110,404** | **1,249,152** | unmeasured | **8,910** | **365** | | | | **37** | **1** | **0** |

**Chain B: bidirectional pilot (Claude `claude-fable-5-2` lead, Codex builder and reviewer, Claude Sonnet TDD)**

| Role | Session | uncached_input | cache_read | cache_write | output | reasoning_output | 1st-turn write / read | quota | T3 runs | tool calls | retries | check-result rejections |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TDD worker (Claude `claude-sonnet-5-5`, T3 delegate) | B-tdd | 8 | 232,124 | 45,683 | 1,122 | 52 | 34,611 / 26,896 | absent | 1 | 3 | 0 | 0 |
| Builder (Codex `gpt-6.2-sol`) | B-build | 38,575 | 370,048 | unmeasured | 3,025 | 0 | unmeasured / 0 | present | 2 (second run is the resume after its TDD child, not a retry) | 10 (9 exec, 1 delegate) | 0 | 0 |
| Independent reviewer (Codex `gpt-6.2-sol`) | B-review | 29,070 | 108,800 | unmeasured | 966 | 0 | unmeasured / 0 | present | 1 | 4 | 0 | 0 |
| **Chain B workers** | 3 sessions | **67,653** | **710,972** | 45,683 Claude + Codex unmeasured | **5,113** | **52** | | | | **17** | **0** | **0** |

**Lead sessions: total over the pilot window, not attributable per role**

| Chain | Session | Window (UTC, 2026-12-05) | uncached_input | cache_read | cache_write | output | reasoning_output | 1st-turn write / read | quota | T3 runs | tool calls |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A (Codex `gpt-6.2-sol`) | A-lead | 16:07:47–16:14:49, lead-thread runs 3–6, includes the retry | 62,229 | 1,243,392 | unmeasured | 8,200 | 242 | unmeasured / 4,736 | present | 4 | 19 (16 exec, 3 delegate) |
| B (Claude `claude-fable-5-2`) | B-lead | 20:56:56–21:00:54, runs 1–3 | 24 | 896,295 | 75,847 | 14,888 | 982 | 36,356 / 26,896 | absent | 3 | 12 (2 delegate, 1 thread read) |

**Sessions, isolation and the cache**

- **Chain A:** 4 sessions in the accepted attempt (lead, builder, TDD worker, reviewer), 6 with the retry. Isolation requires the TDD worker/builder split (ADR-0001) and the independent reviewer; the lead runs the chain. No optional session in the accepted attempt; the retry's two sessions are a retry (a brief that treated the TDD evidence log as a blocker), not isolation. The T3 lead thread's six runs used two Codex sessions: runs 1–2 (the earlier, unaccepted pilot) and runs 3–6 (A-lead), so A-lead started a fresh provider session. No provider switch. The reviewer still started with a 0 first-turn cache read, so a cold Codex first turn is not only a switch cost.
- **Chain B:** 4 sessions (lead, builder, TDD worker, reviewer), all required by the same rules; none optional. Provider switches: Claude lead to Codex builder (builder first-turn read 0), Codex builder to Claude Sonnet TDD (a model the lead did not use: first-turn write 34,611, read 26,896), Claude lead to Codex reviewer (first-turn read 0). These are route costs. With chain A's reviewer also at 0, n = 2 cannot separate the switch from Codex's own cold start.
- **`check-result`:** every result in both accepted chains passed unchanged. Chain A's retried result was a valid `blocked` result, not a rejection.
- **Not comparable as-is:** Claude reports nearly all input as cache reads and writes (uncached 8 and 24), while Codex cache writes are unmeasured. The adoption bar's "uncached input plus output" would count Claude cache writes as free and Codex cache writes as unknown. Any comparison across providers needs priced cost.

**Not accepted, not charged above:** the first attended run (`mac-pilot-clamp-*`, held before review). Its `check-result` rejections were 3: TDD `invalid execution status` once, and the builder's `missing or invalid candidate checks` from both leads. Sessions: lead runs 1–2 (56,371 / 514,432 / unmeasured / 3,794 / 350), builder (30,330 / 367,488 / unmeasured / 2,801 / 25), TDD native child on `gpt-6.2-astra` (25,201 / 195,072 / unmeasured / 1,334 / 47), and two checkpoint-recovery sessions (16,826 / 157,568 / unmeasured / 927 / 0 and 28,902 / 411,648 / unmeasured / 2,618 / 149). Columns are uncached_input / cache_read / cache_write / output / reasoning_output.

**How each ID resolved.** Every accepted-chain ID exited 0 by ID.
- `mac-pilot-format-proof-tdd-20261205` had 2 candidates. Only the forked child returns the result; the builder names the ID in its brief.
- `mac-pilot-format-proof-writer-20261205` had the same 2 candidates. Only the builder returns the result.
- `mac-pilot-format-proof-review-20261205` had 1 candidate.
- `cross-mac-codex-claude-tdd-20261205` had 4 candidates: the Sonnet TDD worker (returns the result), the Codex builder (names the ID in its brief), the Claude lead and this measurement's own transcript (first turn names every ID).
- `cross-mac-claude-codex-builder-20261205` had the same 4 candidates. Only the builder returns the result.
- `cross-mac-claude-codex-review-20261205` had 3 candidates: the reviewer, the lead and this measurement.
- The retry and unaccepted sessions came from `--session` on files found by their session-log parent link (`parent_thread_id`), the first-turn IDs and the T3 run windows.

**What the instrument got wrong on real data** (new tickets, not fixed here):
1. A Codex native child spawned without a history fork, whose brief does not name its own ID, is never a candidate even though it returns the result. `mac-pilot-clamp-tdd-20261205` exits 2 with "no session starts". `mac-pilot-format-rerun-tdd-20261205` exits 2 with "2 sessions start, none returns" (the lead and the builder). The child links to its parent only by `session_meta.parent_thread_id`.
2. A lead that quotes a worker's result in its own reply counts as returning it. `mac-pilot-clamp-writer-20261205` exits 2 with 4 candidates and 2 returning (the lead and the builder).
3. Candidates have no time bound, so any later session whose first turn names the ID is listed, including this measurement's own transcript, for 3 of the 6 IDs. "Charge every candidate" over-charges unless each is checked.
4. Not an instrument fault, but it affects "same models": the native TDD children in the retry and in the unaccepted run executed `gpt-6.2-astra`, while the accepted forked TDD child ran `gpt-6.2-sol`.

Session key: A-tdd `rollout-2026-12-05T10-11-58-01a246f9-ffe3-75d1-93d2-57d25fc43c94.jsonl`, A-build `rollout-2026-12-05T10-11-36-01a246f9-a9d2-7470-beab-0178a9ea0d9d.jsonl`, A-review `rollout-2026-12-05T10-13-44-01a246fb-9bd5-7b20-8eb2-60677a6d2c29.jsonl`, A-rbuild `rollout-2026-12-05T10-08-44-01a246f7-09ae-7712-a6eb-f1fae649dd50.jsonl`, A-rtdd `rollout-2026-12-05T10-09-05-01a246f7-5c88-75e1-826c-1e7e8adb2fd8.jsonl`, A-lead `rollout-2026-12-05T10-07-47-01a246f6-29ea-7c11-88b4-1eb5fb81ea19.jsonl`, B-tdd `05a4efa5-4c54-4682-afc7-2d9611250746.jsonl`, B-build `rollout-2026-12-05T14-57-55-01a247ff-c8c9-78e0-bf7a-efced8fc663b.jsonl`, B-review `rollout-2026-12-05T14-59-57-01a24801-a61b-7db3-a31d-826d48fd1625.jsonl`, B-lead `2018116a-1d4c-44b3-9f34-863a95155c3f.jsonl`. Unaccepted run: lead `…T09-38-22-01a246db-3a00…`, builder `…T09-39-05-01a246db-e32f…`, TDD `…T09-39-15-01a246dc-0b5f…`, recovery `…T09-39-16-01a246dc-0ec9…` and `…T09-41-47-01a246de-5bbc…`.
