# 12: Each brief carries only its own role's contract, and the lead reads a result once

Status: reverted (ticket 13 missed the bar; revert 1433380, owner 2026-12-07)
Category: enhancement
Blocked by: 11 for the merge only (the baseline must exist before the brief changes reach live runs). 07 resolved (b1d9f4c); building on `token/12-compact-brief` from that commit.
Weight: Standard. It changes every T3 brief.
Decisions: None
Stage: 1, token efficiency. Reversible: revert if ticket 13 misses the bar.

## Parent

`.scratch/t3-environments/spec.md`, **Token efficiency (draft amendment, 2026-12-06)**

## What to build

Change T3's **Portable assignment** and **Plan and build** so a brief holds one role's contract and the lead and the builder read a child's result once. The spec's amendment is the contract; quote it in the brief:

> Each brief carries only its own role's contract: status values, field types, one example, and the assignment-specific objective, revision, scope and checks. Stable text that every brief shares is cited at a pinned commit SHA instead of being copied. Inline it only where the worker cannot read that commit. A child's result is read once, from its completion payload. The full thread activity is read only for recovery or a failed check. No gate, check or reproduction step is removed.

Observed waste this targets (pilot builder thread, 2026-12-05): the Codex builder read the TDD worker's thread twice, the second time at `maxCharsPerItem` 8000, after T3 had already delivered the completion. One commit command failed and was rerun. The token cost of each is not yet measured (ticket 11).

Not in scope: shortening checks, dropping the builder's red reproduction, skipping `check-result`, or changing the stage, Ask or review rules.

## Files

`skills/autopilot/T3.md` (**Portable assignment**, **Plan and build**, and **Retry and resume** only to say activity reads remain for recovery), `tests/test_skills.py`. `skills/autopilot/bin/check-result` stays unchanged. If it needs to change, stop and report.

## Acceptance criteria

- [ ] **Portable assignment** says a brief carries only its role's status values, field types and example, and cites shared text at a pinned SHA that the worker can read. Text the worker cannot read at that commit is inlined.
- [ ] A brief puts the shared, pinned text first, byte-identical across sibling briefs, and the assignment's text last, so sibling sessions on the same provider and model can read the shared prefix from the cache.
- [ ] Bounded lookups and single deterministic commands stay in the host tool or the owning session (T3's small-task rule already says this; cite it). No new delegate is added for them.
- [ ] A nested TDD brief gets the TDD worker's contract only.
- [ ] **Plan and build** has the lead, and a builder awaiting its TDD worker, take the result from the completion payload once. Activity reads stay for **Retry and resume** and for a failed `check-result`.
- [ ] One `tests/test_skills.py` test per rule, each shown red first. The existing test that pins each role example to `check-result` stays green.
- [ ] The report carries the restatement list for the brief and result-read rules across `skills/`, `README.md`, `GLOSSARY.md` and `docs/`, and the state of each caller of **Portable assignment**.

## Comments

- 2026-12-06, build report (branch `token/12-compact-brief`, head 4f132e1 from b1d9f4c; `tests/test_skills.py + tests/test_check_result.py: 491 passed`). Reviews: 2944941 FINDINGS, 358baa9 FINDINGS, 4f132e1 CLEAN, a fresh reviewer each round. Handed to the orchestrating thread's merge gate after ticket 11.
  - **Departure from the ticket, and why.** The criterion "bounded lookups stay in the host tool or the owning session" rested on a wrong premise: T3's small-task rule sends bounded lookups to the small-task delegate, and only a single deterministic command runs in the host tool. Saying they "get no portable brief" would have left that delegate without a result block, so `check-result` would reject it. The text now says they follow the small-task rule. Moving lookups into the owning session would change routing and needs its own decision.
  - **Rules as built.** **Portable assignment**: each brief carries only its role's contract; shared text is cited at the brief's base revision, which the worker verifies; anything not committed there is inlined; a worker that cannot read a cited path returns `blocked` naming it; shared text first, the assignment's last. A builder's brief carries its nested TDD worker's brief as a separate block with the TDD contract only, and tells the builder to take that worker's result once from its completion payload, reading the thread only when the payload has no valid result block. **Plan and build**: the lead takes each child's result once, from its completion payload; the lead reads full thread activity only under **Retry and resume** or when `check-result` rejects. **Retry and resume**: the lead's live reads use the completion payload, so a replacement orchestrator can still collect a finished result from activity.
  - **Restatement list.** Edited: T3.md **Portable assignment** (the old "include instructions inline or cite at a named revision" and "copy the status values, field types and role example into the brief, including nested TDD briefs" sentences are gone and tested absent), **Plan and build**'s `check-result` paragraph, **Retry and resume**. Standing: T3.md's opening small-task rule (cited), "Explicitly authorize any nested TDD or review workers in the brief", the base-revision check and `blocked` return, the remote writer's recovery through **Retry and resume**, "Validate the returned red evidence before the builder reproduces it"; SKILL.md's owner's-thread result hand-back, "Take back each result with evidence", the attended/unattended brief line, "The lead posts the entries once", "Brief each delegate with its role and resolved route", the TDD worker's recorded test and expected failure. `README.md`, `GLOSSARY.md`, `docs/`: none state either rule.
  - **Callers of Portable assignment.** `delegate_task` dispatch; builder dispatch (now hands on the TDD worker's brief and the read-once rule); TDD worker (gets only its contract, through the builder); reviewer, recheck, arbiter and the Security delegate; the fixer through Roles' **Attempts**; the triage and weighting brief; stage-route delegates and Finish's retrospective and cleaner. None needed a text edit. `tests/test_check_result.py` reads **Result examples**, unchanged and green.
  - **For ticket 13.** In a product repo, the autopilot contract text is never committed at the product's base, so it is always inlined; the saving there comes from leaving out the other roles' contracts. Citations pinned to each brief's base are byte-identical only within one ticket's chain.
  - **Found outside this diff, sent to the orchestrating thread.** A worker told to return `blocked` with its observed revision is rejected by `check-result` (`wrong result revision`), so that transition stays pending.
