# 07: A remote writer starts from the exact base, and the lead fetches and verifies its exact candidate

Status: ready-for-agent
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

- [ ] `T3.md` has the lead make the base reachable from the selected project before a remote dispatch, and the brief requires the worker to verify its checkout revision before editing.
- [ ] The result names the candidate ref and SHA; the lead fetches it, confirms the SHA, and opens the check evidence without the worker's session before integration. The candidate ref is kept until then, and **Finish** does not remove it earlier.
- [ ] `bin/acceptance` stays a lead host command.
- [ ] One `tests/test_skills.py` test per rule, each shown red first; any new `check-result` exit path has its test.
- [ ] The report carries the restatement list for base and candidate handling across `skills/`, `README.md`, `GLOSSARY.md`, `docs/` and ADR-0001, and the state of each caller of **Plan and build**.
- [ ] `tests/test_skills.py` is green, and `tests/test_check_result.py` if touched.
