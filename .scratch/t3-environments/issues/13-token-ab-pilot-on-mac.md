# 13: Attended A/B pilot: the same chain on the Mac, before and after the compact brief

Status: ready-for-human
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
