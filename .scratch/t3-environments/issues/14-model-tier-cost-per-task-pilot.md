# 14: Attended pilot: priced cost per accepted task, lower-tier routes against all-Opus

Status: resolved (2026-12-07: run; builder and TDD worker met the bar on Sonnet; no route change needed, see Comments)
Category: enhancement
Blocked by: 11; 13 (so the brief version is fixed in both arms)
Weight: Standard. Its result may change default role routes.
Decisions: cost is API list price, with Codex's observed quota (`rate_limits`) reported alongside, since Claude's logs carry no quota field (owner, 2026-12-06)
Stage: 1, token efficiency. Attended pilot: yes. Mac only. It changes no saved route. A route change after it is a `routes set` with the owner's yes.

## Parent

`.scratch/t3-environments/spec.md`, **Token efficiency (draft amendment, 2026-12-06)**

## What to build

Run the same chain in two arms, with the brief version, fixture, base and gates held fixed:

- **All-Opus:** every role on Claude Opus 5.5 (`claude-opus-5-5`), as `inherit-parent` gives today.
- **Tiered:** TDD worker and builder on Sonnet 5.5 (`claude-sonnet-5-5`), small read-only tasks on Haiku 5.5 (`claude-haiku-5-5`), the independent reviewer on Opus 5.5. Escalation at attempt 3 goes to Opus (Roles' **Attempts**), and the arm pays for it.

Use two fixtures, because a trivial fixture flatters a cheap model. One is the ticket 05 clamp fixture. The other replays a merged Standard ticket from this repo's history from its base SHA, with its merged tests as acceptance. Triage picks the ticket. Three chains per arm per fixture, alternating the arms: 12 chains in all. Report the pilot's own spend.

The amendment is the script; quote it in the brief:

> Compare tiers by priced cost: each token class times that model's list price, from the provider's pricing page on the run date, with the source and date recorded. Divide by accepted assignments, counting retries, escalations and abandoned chains.

## Files

This ticket file only. A defect found in 11, 12 or 13 is filed as a new ticket.

## Acceptance criteria

- [ ] A price table: model, uncached input, cache write, cache read and output price, with the source URL and the date read. Prices are not taken from memory. Codex sessions also show their observed quota from `bin/usage`, or `absent`.
- [ ] Per chain and per role: `bin/usage` output, session count, cache writes against reads, attempts and escalations, and `check-result` lines.
- [ ] Per arm and fixture: total priced cost across all attempts divided by accepted assignments, and the median per accepted chain. An absent counter, or an arm with no accepted chain, makes that comparison inconclusive.
- [ ] The comparison against the spec's proposed tier bar, per role, with the n. The report says plainly what was met and what was not.
- [ ] A recommended route per role, applied only on the owner's yes, through `routes set … for this repo`.
- [ ] Stop what you start (ticket 10's procedure).

## Comments

### 2026-12-07 — tier pilot (05:11–06:28 UTC)

**Result.** On both fixtures, the tiered route met the bar for the builder (which also covers the fixer) and for the TDD worker. Median priced cost per accepted assignment:

| Role | Clamp | Replay |
|---|---|---|
| Builder | −56% | −48% |
| TDD worker | −30% | −45% |

Charged on total cost across all attempts ÷ accepted chains, the falls are larger.

There was no gate regression:
- **Acceptance:** 3/3 against 3/3 on the clamp fixture; 2/3 against 2/3 on the replay fixture.
- **Ticket attempts:** 7 against 7 on the replay fixture.
- **Rejections:** the tiered arm's two escalations are charged to it. The one `check-result` rejection fell in the all-Opus arm.

The reviewer ran Opus in both arms, so the pilot does not test a cheaper reviewer. No small read-only task was dispatched in either arm, so Haiku is untested. With n = 3 chains per arm per fixture, and 2 accepted per replay arm, the medians are indicative, not stable.

**Prices.** Read 2026-12-07 from https://platform.claude.com/docs/en/about-claude/pricing (docs.claude.com redirects there). USD per million tokens:

| Model | Input | 5m cache write | 1h cache write | Cache read | Output |
|---|---|---|---|---|---|
| Opus 5.5 | 4 | 5 | 8 | 0.20 | 20 |
| Sonnet 5.5 | 2 | 2.50 | 4 | 0.10 | 10 |
| Haiku 5.5 (prompt ≤100k) | 0.10 | 0.125 | 0.20 | 0.01 | 0.50 |
| Haiku 5.5 (prompt >100k) | 0.50 | 0.625 | 1 | 0.05 | 2.50 |
| Fable 5.2 | 8 | 10 | 16 | 0.20 | 40 |

How these were applied:
- The page does not say how thinking is billed. The logs report thinking as a subset of `output_tokens` (`output_tokens_details.thinking_tokens`), so output is priced once, thinking included.
- Every cache write in the pilot was a 1h write. The logs' `cache_creation` split shows 0 at 5m.
- Codex quota: absent. No Codex session ran.

**Setup.**
- **Leads:** each chain had a fresh Opus 5.5 lead (effort medium) in its own thread. The lead followed `T3.md` and Roles' **Attempts** at `d81b00d` (`git show`) and wrote every brief itself. Lead prompts were identical apart from arm and IDs.
- **Delegates:** every delegate went through T3 `delegate_task`, provider `claudeAgent`, effort medium.
  - All-Opus arm: every role on `claude-opus-5-5`.
  - Tiered arm: builder, fixer and TDD worker on `claude-sonnet-5-5`; reviewer on `claude-opus-5-5`; small tasks on `claude-haiku-5-5`; attempt 3 escalated to `claude-opus-5-5`.
- **Clamp fixture:** ticket 05's `mcp:1e070e12-…`, base `c5318289…`.
- **Replay fixture:** ticket 02 (`bin/check-result`), the merged Standard ticket.
  - The base is the `a939163` tree with no history. On top of it sit the contract `T3.md`, `SKILL.md` and `test_skills.py` from `3953725`, plus a restated ticket with an interface table naming the exit codes and stderr phrases. That table is the same in both arms.
  - Fixture base: `d1659754db8d10b5fca99be172f1f1cebf019225`.
  - Hidden acceptance: `tests/test_check_result.py` from `3953725`. The merged `check-result` passes it 36/36 on this base.
- **Order:** four chains per round, one per arm × fixture, launched in alternating order. Three rounds, 12 chains.
- **Measurement:** every session with `bin/usage --session`. Sessions were attributed by the T3 title, which carries the assignment ID. `bin/usage ID` exits 2 for Claude builders (ticket 20). Each request was priced from the same deduplicated records, and the totals were checked equal to `usage`'s.

**Per chain.** Costs are priced at list.

| Chain | Accepted | Ticket attempts | Escalations | Sessions | Builder + fixers | TDD | Reviewer | Lead | Chain |
|---|---|---|---|---|---|---|---|---|---|
| opus-clamp-1 | yes | 1 | 0 | 4 | $0.62 | $0.27 | $0.38 | $1.27 | $2.53 |
| opus-clamp-2 | yes | 1 | 0 | 4 | $0.55 | $0.38 | $0.26 | $1.07 | $2.27 |
| opus-clamp-3 | yes | 1 | 0 | 4 | $0.63 | $0.26 | $0.06 | $1.09 | $2.04 |
| tier-clamp-1 | yes | 1 | 0 | 4 | $0.30 | $0.18 | $0.26 | $1.04 | $1.78 |
| tier-clamp-2 | yes | 1 | 0 | 4 | $0.27 | $0.19 | $0.26 | $1.11 | $1.83 |
| tier-clamp-3 | yes | 1 | 0 | 4 | $0.22 | $0.19 | $0.37 | $1.18 | $1.95 |
| opus-replay-1 | yes | 1 | 0 | 4 | $1.03 | $0.63 | $0.67 | $1.31 | $3.63 |
| opus-replay-2 | yes, at attempt 3 | 3 | 1 (same model) | 10 | $2.55 | $1.75 | $2.00 | $2.80 | $9.09 |
| opus-replay-3 | no, parked | 3 | 1 (same model) | 11 | $2.81 | $1.76 | $3.22 | $3.51 | $11.29 |
| tier-replay-1 | yes, at attempt 3 | 3 | 1 (to Opus) | 10 | $1.40 | $1.03 | $2.15 | $2.36 | $6.95 |
| tier-replay-2 | no, parked | 3 | 1 (to Opus) | 10 | $1.43 | $0.99 | $2.84 | $2.66 | $7.91 |
| tier-replay-3 | yes | 1 | 0 | 4 | $0.44 | $0.28 | $0.75 | $1.35 | $2.82 |

Notes on the chains:
- **`check-result`:** every result returned `check-result: accepted completed`, exit 0, with one exception. opus-replay-3's second review returned malformed JSON: `check-result: invalid result JSON at line 17`, exit 2. A fresh reviewer replaced it, so that chain ran 4 reviews.
- **Red reproduction:** every builder and fixer reproduced its TDD worker's red before editing production code.
- **Hidden tests:** every replay candidate passes them 36/36, all 14 of them, including the 8 whose review came back FINDINGS. The replay reviewers' findings were edge cases beyond the merged tests: closed stdin, deep JSON nesting, arbiter `ruling` unchecked, `NaN`. The Opus reviewer, the same in both arms, set the replay attempt counts.
- **opus-clamp-3's $0.06 reviewer:** it wrote only 1,396 cache tokens, because it read a prefix an earlier, near-identical clamp review had cached. That one session moves the clamp reviewer total÷accepted to +29%, though both arms ran the same model.

**Token classes per fixture, role and arm.** Sums over all sessions:

| Fixture | Role | Arm | Sessions | Uncached | Cache write (all 1h) | Cache read | Output | Reasoning | Cost |
|---|---|---|---|---|---|---|---|---|---|
| clamp | builder | opus | 3 | 54 | 151,686 | 1,798,974 | 11,291 | 171 | $1.80 |
| clamp | builder | tier | 3 | 50 | 136,570 | 1,514,651 | 8,704 | 31 | $0.78 |
| clamp | tdd | opus | 3 | 18 | 95,466 | 465,805 | 2,917 | 150 | $0.92 |
| clamp | tdd | tier | 3 | 18 | 121,897 | 489,005 | 2,208 | 0 | $0.56 |
| clamp | reviewer | opus | 3 | 12 | 70,062 | 301,805 | 3,616 | 346 | $0.69 |
| clamp | reviewer | tier | 3 | 12 | 96,039 | 273,604 | 3,419 | 136 | $0.89 |
| clamp | lead | opus | 3 | 112 | 231,282 | 4,116,648 | 37,651 | 1,671 | $3.43 |
| clamp | lead | tier | 3 | 116 | 221,238 | 4,260,272 | 35,517 | 1,482 | $3.33 |
| replay | builder | opus | 7 | 200 | 461,942 | 7,023,704 | 63,765 | 7,076 | $6.38 |
| replay | builder | tier | 7 | 148 | 408,430 | 5,123,255 | 42,091 | 3,321 | $3.27 |
| replay | tdd | opus | 7 | 82 | 356,262 | 2,749,674 | 36,293 | 4,624 | $4.13 |
| replay | tdd | tier | 7 | 58 | 352,845 | 1,820,130 | 26,310 | 2,449 | $2.30 |
| replay | reviewer | opus | 8 | 118 | 485,700 | 4,358,458 | 56,588 | 20,691 | $5.89 |
| replay | reviewer | tier | 7 | 130 | 476,813 | 4,654,116 | 49,926 | 14,798 | $5.74 |
| replay | lead | opus | 3 | 236 | 357,446 | 11,878,677 | 119,081 | 8,894 | $7.62 |
| replay | lead | tier | 3 | 190 | 325,002 | 8,349,494 | 104,999 | 5,608 | $6.37 |

**Against the tier bar.** Total is total ÷ accepted; Median is the median per accepted chain. n accepted is 3/3 on clamp and 2/2 on replay (all-Opus / tiered).

| Role | Clamp total | Clamp median | Replay total | Replay median | Bar (≥25% lower on both) |
|---|---|---|---|---|---|
| Builder + fixer | $0.60 → $0.26 (−56%) | $0.62 → $0.27 (−56%) | $3.19 → $1.64 (−49%) | $1.79 → $0.92 (−48%) | **met** |
| TDD worker | $0.31 → $0.19 (−39%) | $0.27 → $0.19 (−30%) | $2.06 → $1.15 (−44%) | $1.19 → $0.65 (−45%) | **met** |
| Reviewer | $0.23 → $0.30 (+29%) | $0.26 → $0.26 (0%) | $2.94 → $2.87 (−2%) | $1.34 → $1.45 (+9%) | not tested: Opus in both arms |
| Small read-only | none dispatched | | | | not tested |
| Lead (Opus, both arms) | $1.14 → $1.11 | $1.09 → $1.11 | $3.81 → $3.19 | $2.05 → $1.86 | not a tier change |
| Whole chain | $2.28 → $1.86 (−19%) | $2.27 → $1.83 (−19%) | $12.00 → $8.84 (−26%) | $6.36 → $4.89 (−23%) | for context |

**Recommended routes.** No `routes set` is needed. This Mac's defaults (`~/.config/autopilot/routes.md`) already put the TDD worker on `claude-sonnet-5-5`. They put the builder and fixer on Codex `gpt-6.2-sol`, with `claude-sonnet-5-5` as the availability fallback. The pilot supports both choices over Opus, but it did not compare Sonnet with Codex, so it gives no reason to change the builder's primary. The reviewer (default `claude-sonnet-5-5`), the arbiter, and the small-task route (default Codex `gpt-6-luna`, Haiku fallback) were not varied, so they stay. A repo or run that sends builders to Claude without a route, such as `inherit-parent`, should pin builder and TDD worker to `claude-sonnet-5-5`, with escalation to `claude-opus-5-5`; that is the tiered arm. Applying that anywhere is the owner's call.

**Spend.** 12 chains, 73 sessions, $54.10 at list price: all-Opus $30.85, tiered $23.25. This thread's own share since 04:50 UTC was $8.18, covering fixture setup, launches, measurement and this report. Pilot total: $62.28.

**Cleanup** (ticket 10's procedure):
- All 12 lead threads are settled.
- The scoped `lsof -a -d cwd +D <worktree>` check returned no lines for all 18 pilot worktrees: 6 clamp, 12 replay.
- No worktree had tracked changes. One held the untracked `tdd-evidence.log` the brief allowed, which was moved out to the session scratchpad. All 18 were removed without force.
- `git worktree list` now shows only each fixture root, and T3's worktree folders for both fixtures are empty.
- Candidate branches remain in the fixtures as evidence.
- The replay fixture is a session-scratchpad repo, swept after 24h idle. It is registered in T3 as project `mcp:7c2c2999-…` ("ab14 replay fixture").
- A replay lead wrote two memory notes under its own fixture's Claude project folder (`~/.claude/projects/<fixture>/memory/`), not this repo's.
