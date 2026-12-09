# 03: A replacement lead recovers a lost dispatch from the checkpoint alone, or parks it

Status: resolved (audit of 3953725, 2026-12-06)
Category: enhancement
Blocked by: 02
Weight: Standard. It decides when a second writer may start.
Decisions: None
Stage: 1. Attended pilot: no (ticket 05 exercises it).

## Parent

`.scratch/t3-environments/spec.md`

## What to build

Before dispatch the lead checkpoints the effective target and the stable request ID, so a replacement lead that has only that checkpoint can find the original assignment, collect its result if it finished during the outage, or park it with retries and fallback held. The spec's decision is the contract; quote it in the brief:

> Before dispatch, checkpoint the effective target and stable request ID. Add task, thread, and worktree evidence when T3 returns it. A replacement lead uses the saved checkpoint to recover the original assignment, including its result if it finished during the outage. If the lead cannot establish the writer's state, park the assignment and hold retries and fallback for that work.

Story 13. Today `T3.md`'s **Retry and resume** checkpoints the `clientRequestId` but not the effective target, and says "park it for recovery" without holding retries and fallback; Roles' **Record** checkpoints the route but not the target. The comment's amendment is an acceptance criterion: "a fresh lead recovers a lost dispatch from the checkpoint alone, or parks it with retries and fallback held, including a writer that finished during the outage."

## Files

`skills/autopilot/SKILL.md` (`## Roles` **Record** and **Attempts**: the harness-neutral hold), `skills/autopilot/T3.md` (**Retry and resume**), `tests/test_skills.py`.

## Acceptance criteria

- [ ] Roles' **Record** checkpoints the effective target before dispatch; **Attempts** holds retries and availability fallback for an assignment whose writer state can't be established.
- [ ] `T3.md`'s **Retry and resume** recovers from the checkpoint alone: the saved target and `clientRequestId` find the original task; a task that finished returns its existing result, which goes through `check-result` (ticket 02); a writer whose state can't be established is parked and no retry or fallback writer is dispatched for that work.
- [ ] One `tests/test_skills.py` test per rule, each shown red first.
- [ ] The report carries the restatement list for park, retry and fallback across `skills/`, `README.md`, `GLOSSARY.md`, `docs/` and ADR-0001's last paragraph, and the state of each caller of **Retry and resume** and Roles' **Attempts**.
- [ ] `tests/test_skills.py` is green.

## Comments

- Roles' **Record** and **Attempts** are edited. T3's route-resolution error path and **Retry and resume** are edited. The checkpoint includes the original dispatching thread ID so a replacement can inspect its activity even when the launch reply never reached the tracker. Match the stable request ID and effective target before adopting a task or result. An unresolved writer holds retries and fallback for that assignment.
- Restatements. Roles' build and repair attempts and T3's launch-error and resumed-assignment callers use the hold. Launch's Preflight fallback is a pre-dispatch availability choice and stands. Launch's explicit resume still stops the old lead. Run's **Reload state**, **Report**, and **Stop** use the tracker and existing parked-work rules and stand. The glossary's Availability fallback, ADR-0001's route, retry, timeout and handoff paragraphs, and the README and how-it-works diagrams showing arbiter parking stand. T3's route editor and **Finish** stand.
- Verification. The adapter and Roles assertions failed first and then passed in the 457-test targeted suite. T3's ability to expose a lost launch receipt or completed result to a fresh lead still needs the attended ticket 05 pilot.
