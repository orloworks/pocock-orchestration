# 12: Each brief carries only its own role's contract, and the lead reads a result once

Status: ready-for-agent
Category: enhancement
Blocked by: 11 (the baseline must exist before the brief changes); 07 (shares `T3.md`: the orchestrating thread builds 06 and 07 first, owner 2026-12-06)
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
