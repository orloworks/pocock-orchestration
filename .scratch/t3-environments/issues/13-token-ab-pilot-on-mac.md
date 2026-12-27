# 13: Attended A/B pilot: the same chain on the Mac, before and after the compact brief

Status: resolved (2026-12-07)
Category: enhancement
Blocked by: 11, 12
Weight: Standard. Its numbers decide whether ticket 12 is kept or reverted.
Decisions: the bar counts cache writes, because Claude reports nearly all input as cache reads and writes; Codex cache writes are logged as 0 and stay unmeasured (owner, 2026-12-06)
Stage: 1, token efficiency. Attended pilot: yes. Mac only.

## Parent

`.scratch/t3-environments/spec.md`, **Token efficiency (draft amendment, 2026-12-06)**

## What to build

In the disposable Mac fixture used by ticket 05, run three equivalent chains (TDD worker, builder, independent reviewer) with briefs from the commit before ticket 12, and three with briefs from the commit after it. Before: `d81b00d` (ticket 11 merged, ticket 12 not; it already has the 07 follow-up `36212af`). After: `c6fbbbb` (ticket 12 merged; its skill text equals `dcbf44d`). The two differ only in ticket 12's `T3.md` and test changes. Hold routing, base, roles, providers and models fixed across both arms. Use the bidirectional pilot's Claude lead, Codex builder and reviewer, and Claude TDD worker. Alternate the arms, so time of day and cache warmth fall on both. Name every role's model in its route, including any nested child: in the baseline, unforked Codex TDD children ran `gpt-6.2-astra` while the forked one ran `gpt-6.2-sol` (ticket 11's `## Comments`). Measure each session with `bin/usage`, using `--session` where it exits 2; a Codex native child that was not forked needs `--session` until ticket 15 lands. Write the report below this ticket.

The amendment's definition and bar are the script; quote them in the brief:

> One TDD worker, builder and independent reviewer chain on the same fixture, base, roles and models, where every result passes `check-result`, the builder reproduces the red, and the review is `CLEAN`.

> Proposed adoption bar (a proposal, not a measured value): with three chains in each arm on the Mac, the median per-chain uncached input plus cache writes plus output, including the lead's share, falls by at least 15%, with no rise in retries or rejections and every gate passing.

## Files

This ticket file only. A defect found in 11 or 12 is filed as a new ticket.

## Acceptance criteria

- [ ] Per chain and per role: `bin/usage` output, turns, tool calls, retries and `check-result` lines. Each absent counter is shown as absent. Cache reads and writes are shown apart from uncached input. A character count of what the lead read is labeled as a proxy.
- [ ] A medians table for each arm, with the measured change against the proposed bar and the n. The report says plainly whether the bar was met.
- [ ] The report also gives total observed usage across all attempts divided by the number of accepted assignments in each arm. Include spend on abandoned and rejected chains. If a required counter is absent or there are no accepted assignments in an arm, report the affected comparison as inconclusive.
- [ ] The decision: keep ticket 12, or revert it and keep the measurement. The owner's yes is recorded.
- [ ] Stop what you start: threads settled, the scoped `lsof` check is clean, and worktrees are removed without force (ticket 10's procedure).

## Comments

### 2026-12-07 — A/B run (03:31–03:44 UTC)

**Result: the bar was not met.** The median per-chain sum fell 7.2% (202,993 → 188,373), against a 15% bar. n = 3 chains per arm. All 6 chains were accepted: every result `check-result: accepted completed` (exit 0), every builder reproduced the red before editing `clamp.py`, every review `CLEAN`. 0 retries, 0 rejections, 0 fallbacks in both arms. All three counters in the bar are present for every session; Codex `cache_write` is a logged 0 and stays unmeasured (spec), so Codex sessions contribute uncached input and output only.

**Setup.** Disposable fixture `mcp:1e070e12-…` (clamp, base `c53182891e2e…`). Each chain: a fresh Claude Fable 5.2 lead (effort medium), launched as its own thread and told to follow `T3.md` at its arm's commit only (`git show <SHA>:skills/autopilot/T3.md`); Codex `gpt-6.2-sol` builder (reasoningEffort low, worktree); Claude Sonnet 5.5 TDD worker (effort high) dispatched by the builder through T3 into the builder's checkout; Codex `gpt-6.2-sol` reviewer (low). Lead prompts were identical apart from the arm and IDs, and wrote every brief themselves. Arms ran in pairs, one of each at the same time, three rounds, launch order alternating. Before = `d81b00d`, after = `c6fbbbb`. Measured with `bin/usage` (merged at `d81b00d`): every ID resolved with exit 0; leads via `--session`. All 12 Codex rollouts and 6 lead sessions in the window are accounted for; none unmatched.

**Per chain** (bar = uncached input + cache writes + output; tool calls from the session logs; every lead ran 3 T3 turns, pre-2's lead 4):

| Chain | TDD (Sonnet) | Builder (Codex) | Reviewer (Codex) | Lead (Fable) | Chain bar | Tool calls T/B/R/L |
|---|---|---|---|---|---|---|
| pre-1 | 6 / 45,911 / 966 = 46,883 | 29,484 / – / 2,579 = 32,063 | 29,115 / – / 894 = 30,009 | 26 / 82,227 / 11,785 = 94,038 | 202,993 | 3/7/3/13 |
| pre-2 | 6 / 40,906 / 1,177 = 42,089 | 33,520 / – / 1,936 = 35,456 | 28,060 / – / 525 = 28,585 | 42 / 120,245 / 27,527 = 147,814 | 253,944 | 3/9/3/26 |
| pre-3 | 6 / 40,575 / 667 = 41,248 | 29,085 / – / 1,922 = 31,007 | 35,751 / – / 693 = 36,444 | 26 / 74,403 / 12,603 = 87,032 | 195,731 | 3/7/2/11 |
| post-1 | 8 / 41,017 / 896 = 41,921 | 34,757 / – / 2,262 = 37,019 | 23,736 / – / 573 = 24,309 | 30 / 79,560 / 18,526 = 98,116 | 201,365 | 3/8/2/18 |
| post-2 | 6 / 41,044 / 1,054 = 42,104 | 30,930 / – / 2,223 = 33,153 | 25,325 / – / 575 = 25,900 | 26 / 73,214 / 13,976 = 87,216 | 188,373 | 3/7/3/10 |
| post-3 | 6 / 41,275 / 825 = 42,106 | 9,672 / – / 2,414 = 12,086 | 23,786 / – / 669 = 24,455 | 30 / 78,512 / 18,556 = 97,098 | 175,745 | 3/6/2/13 |

Cells are uncached input / cache write / output = bar contribution; "–" is Codex's unmeasured cache write. Cache reads (outside the bar): leads 964k, 1,741k, 971k (pre) and 1,198k, 972k, 1,190k (post); builders 210k–300k; reviewers 50k–90k; TDD 160k–236k. Reasoning output: Claude leads 719–4,025; Codex 0 throughout.

**Medians per role** (pre → post): TDD 42,089 → 42,104 (0%); builder 32,063 → 33,153 (+3%); reviewer 30,009 → 24,455 (−18.5%); lead 94,038 → 97,098 (+3%). Workers only: 108,699 → 101,157 (−6.9%). Chain: 202,993 → 188,373 (**−7.2%**, bar −15%: **not met**).

**Totals across all attempts ÷ accepted chains** (no abandoned or rejected attempts): 217,556 → 188,494 (−13.4%). The mean falls further than the median because of pre-2's lead (147,814, 26 tool calls, a fourth turn).

**Reading.** The one consistent saving is the reviewer (all three post reviewers below all three pre reviewers), whose brief now carries only its own contract. The TDD worker's cost is flat: its session's fixed start (≈28–35k first-turn cache write) dominates and does not depend on the brief. The leads are half of every chain and vary more between runs than between arms. post-3's builder (12,086) is an outlier low and pre-2's lead an outlier high; with n = 3 neither arm's median is stable to a few percent. On this fixture, the shared contract text is never committed at the base, so the post arm inlines it too (ticket 12's note); the saving comes only from omitting other roles' contracts.

**Cleanup.** All six lead threads settled (their children were already settled). Scoped `lsof -a -d cwd +D <worktree>` returned no lines for all six worktrees, none had tracked changes or untracked files, and all six were removed without force; `git worktree list` shows only the fixture root, and the T3 worktree folder for the fixture is empty. The six candidate branches remain in the fixture repo as evidence.

**Decision (owner, 2026-12-07): revert ticket 12 and keep the measurement**, as the spec says below the bar. Revert `1433380` restores `T3.md` and `tests/test_skills.py` to `d81b00d` exactly. The reviewer's saving (−18.5%) is the lead for any later attempt: a brief that drops other roles' contracts for the reviewer alone would need its own A/B.

