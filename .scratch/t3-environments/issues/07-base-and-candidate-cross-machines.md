# 07: A remote writer starts from the exact base, and the lead fetches and verifies its exact candidate

Status: resolved (reviewed CLEAN 2026-12-06)
Category: enhancement
Blocked by: 06 (shares `T3.md`)
Weight: Standard. It decides which commit the lead integrates.
Decisions: None
Stage: 2. Attended pilot: no (ticket 08 exercises it).

## Parent

`.scratch/t3-environments/spec.md`

## What to build

Before a remote writer starts, the lead makes the exact base reachable from the selected project and the worker verifies its checkout is at that base before editing. The worker's candidate ref is kept until the lead on this Mac has fetched it, confirmed the SHA, and opened the check evidence without the worker's session. The spec's decision is the contract; quote it in the brief:

> Before dispatching a remote writer, make the exact base reachable from the selected project and have the worker verify its checkout revision before editing. Retain the authorized candidate ref until the Mac lead verifies the fetched SHA and can open the corresponding check evidence independently of the worker session. Verify Git evidence before integration. Acceptance stays with the lead.

Story 12.

## Files

`skills/autopilot/T3.md` (**Plan and build**, **Finish** for keeping the candidate ref), `skills/autopilot/bin/check-result` and `tests/test_check_result.py` only if the result needs a candidate ref field it lacks, `tests/test_skills.py`.

## Acceptance criteria

- [x] `T3.md` has the lead make the base reachable from the selected project before a remote dispatch, and the brief requires the worker to verify its checkout revision before editing.
- [x] The result names the candidate ref and SHA; the lead fetches it, confirms the SHA, and opens the check evidence without the worker's session before integration. The candidate ref is kept until then, and **Finish** does not remove it earlier.
- [x] `bin/acceptance` stays a lead host command.
- [x] One `tests/test_skills.py` test per rule, each shown red first; any new `check-result` exit path has its test.
- [x] The report carries the restatement list for base and candidate handling across `skills/`, `README.md`, `GLOSSARY.md`, `docs/` and ADR-0001, and the state of each caller of **Plan and build**.
- [x] `tests/test_skills.py` is green, and `tests/test_check_result.py` if touched.

## Comments

- 2026-12-06, builder (autopilot/t3-routing-followups):
  - **Where the check evidence lives.** On the tracker parent, not in the session. When `check-result` accepts a remote writer's result, the lead fetches `candidate_ref`, confirms the fetched SHA equals `candidate`, and saves the ref, SHA and `checks` there under Roles' **Record**. If the session ended before that, the lead collects the existing result under **Retry and resume** or reruns the brief's checks at the fetched SHA on this Mac.
  - **Result field.** `candidate_ref` is required only when the assignment record says `remote: true` (a builder or fixer whose route's environment is not the dispatching thread's). Records without `remote` behave as before, so Mac-only results still pass. A `candidate_ref` given without `remote` is still validated.
  - **Ref name.** The brief names `refs/autopilot/<assignment ID>/candidate`; `check-result` checks only that the value is a well-formed `refs/` name.
  - `bin/acceptance` is untouched and still named once in `T3.md`.

- 2026-12-06, restatement list (from the builder's report at 55cfbd8). Edited: T3.md Portable assignment (remote flag, checkout check, candidate ref name), evidence table builder and fixer rows, result examples (remote-builder), Plan and build (base reachability; candidate fetch and verify), Finish (retain rule); bin/check-result. Standing: SKILL.md Record, Review, build's Build and Independent review, run's unit worktree check; GLOSSARY.md candidate entries; README.md and docs/how-it-works.md (architecture candidates and the merge-gate line); ADR-0001. Callers of Plan and build: none cite it by name outside T3.md; SKILL.md points to T3.md as a whole, so unchanged. Review of 55cfbd8 against 8edcf93: CLEAN; N2 and N3 fixed, N1 standing (the lead's fetch is the real ref validator).
