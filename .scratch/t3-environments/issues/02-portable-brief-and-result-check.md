# 02: Every T3 delegate gets a portable brief, and its result passes a check before the run advances

Status: resolved (audit of 3953725, 2026-12-06)
Category: enhancement
Blocked by: None (can start immediately)
Weight: Standard. It adds an executable in `skills/autopilot/bin/` that gates every delegate's result.
Decisions: D1 (the brief and result format live in `T3.md`; the check is `skills/autopilot/bin/check-result`)
Stage: 1. Attended pilot: no (ticket 05 is the pilot).

## Parent

`.scratch/t3-environments/spec.md`

## What to build

The lead briefs each T3 delegate (builder, TDD worker, fixer, reviewer, arbiter) with one versioned, human-readable brief that a worker can act on without the lead's scratch files, and reads back a result that a small deterministic check accepts or holds. Missing or inconsistent evidence holds the transition. The spec's decisions are the contract; quote them in the brief:

> Put the seam at dispatch of one assignment. Role policy supplies the objective, revision, scope, checks, and evidence needed. The existing T3 adapter resolves placement and manages the assignment lifecycle. The orchestrator consumes the validated result and owns the next transition.

> Start with one versioned, human-readable brief and a small deterministic result validator. Include required instructions inline or reference portable repository content at a known revision. A role that invokes a full skill or helper declares that dependency and resolves it on the worker.

> Require the result format to distinguish completion, blocked work, and failure. Bind results and role-specific check evidence to the recorded assignment and revision. Missing or inconsistent evidence leaves the transition pending. Keep review verdicts and arbiter rulings distinct from execution status. Use the [run-control spec](../decision-criteria/spec.md) for review status and the arbiter's check rule.

Stories 5, 6, 8, 9, 10 and 11. The reviewer's result reuses the review status line already in Roles' **Review** (`Review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)`); cite it, don't restate it. The arbiter's evidence is the check [Ask](../../../skills/autopilot/SKILL.md#ask)'s arbiter requires; cite it. This ticket adds nothing to `## Ask`.

## Files

`skills/autopilot/T3.md` (dispatch paragraph and **Plan and build**), `skills/autopilot/bin/check-result` (new), `tests/test_check_result.py` (new), `tests/test_skills.py`. Harness-neutral rules stay in SKILL.md `## Roles` (the existing role-policy 02 test); T3.md cites them.

## Acceptance criteria

- [ ] `T3.md` states the brief: a format version, the role, the objective, the recorded assignment (stable request ID) and base revision, allowed edits, the checks to run, the evidence to return, and each skill or helper the role invokes, which the worker resolves and reports by name when missing. Instructions are inline or point at repository content at a named revision, never at the lead's scratch files.
- [ ] A fixer brief gives the finding as evidence and the authorized scope, never the reviewer's remedy as permission (story 8; Roles' **Attempts** already says this, so cite it).
- [ ] `check-result` reads one result and the recorded assignment and exits 0 only for a result whose status is completed, blocked or failed, whose assignment ID and revision match the record, and whose role-specific evidence is present. Every nonzero exit prints one line saying why (CLAUDE.md). A review verdict or an arbiter ruling is read apart from the execution status.
- [ ] `tests/test_check_result.py` covers representative builder, TDD worker, fixer, reviewer and arbiter results, plus: missing evidence, malformed result, wrong revision, wrong assignment ID, a TDD worker's expected red (accepted as progress, not failure), and a completed review with `FINDINGS` (execution completed, verdict not clean). One test per exit path, each shown red first.
- [ ] `T3.md`'s **Plan and build** has the lead run `check-result` on each delegate result and leave the transition pending on a nonzero exit.
- [ ] One `tests/test_skills.py` test per new T3.md rule, each shown red first.
- [ ] The report carries the restatement list for the brief and result across `skills/`, `README.md`, `GLOSSARY.md` and `docs/`, and the state of each caller of `T3.md`'s dispatch.
- [ ] `tests/test_skills.py` and `tests/test_check_result.py` are green.

## Comments

- Implemented the version 1 contract in T3's **Portable assignment** and the CLI in `skills/autopilot/bin/check-result`. The lead supplies the checkpoint record as a JSON file and streams the worker's result on standard input.
- Restatements. T3's dispatch and **Plan and build** are edited. T3's stage routes, triage, standalone build, ticket review, PR review, recheck, arbiter, security and finishing calls use the same adapter dispatch and result check. Roles' **Review** and **Attempts**, Ask's arbiter and sizer, the merge gate, the glossary's Review status and Arbiter entries, and ADR-0001's planning and review rules stand. README and the how-it-works build diagrams describe the general flow and stand. Claude-native dispatch stands under Roles.
- Verification. The added cases failed against the pre-change tree. `TMPDIR=/tmp python3 -m pytest -q tests/test_check_result.py tests/test_skills.py` passed with 457 tests after tickets 02–04. The live T3 handoff is covered by ticket 05.
