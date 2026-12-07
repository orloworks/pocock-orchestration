# 06: A route can name a T3 environment and project, and dispatch shows where each delegate runs

Status: ready-for-agent
Category: enhancement
Blocked by: 05 (the spec proves the Mac handoff before adding placement)
Weight: Standard. It changes route resolution for every role.
Decisions: D2 (a writer routed off this Mac runs attended only until stage 3)
Stage: 2. Attended pilot: no (ticket 08 is the pilot).

## Parent

`.scratch/t3-environments/spec.md`

## What to build

A role route may name a T3 environment and project, layered with today's route precedence. Routes without them dispatch as today. The lead validates the effective target and its capabilities in the selected environment and reports the effective environment, project and provider at `routes show` and at every dispatch. The spec's decisions are the contract; quote them in the brief:

> Extend existing role route precedence with optional T3 environment and project. Validate the effective target and its capabilities in the selected environment.

> An override that cannot honor checkout sharing is unavailable for that assignment.

And the solution's gate: "Enable unattended remote writes only after proving the existing run guard works through the remote T3 session." Until stage 3 lands, a writer role (builder, TDD worker, fixer, merger) whose effective environment is not this Mac keeps the run attended, the same way an unchecked Codex hook does today.

Stories 1 to 4. Out of scope (spec): automatic load balancing and per-machine capacity scheduling.

## Files

`skills/autopilot/SKILL.md` (`## Roles` **Resolution**: the precedence gains the two optional fields), `skills/autopilot/T3.md` (dispatch paragraph, **Route editor**), `tests/test_skills.py`.

## Acceptance criteria

- [ ] Roles' **Resolution** says a route may carry an optional T3 environment and project, resolved with the same precedence; a route without them behaves as today.
- [ ] `T3.md` runs capability discovery for the selected environment, validates the effective target there, passes `target.environmentId` and `target.projectId` to `delegate_task`, and reports the effective environment, project and provider at `routes show` and each dispatch.
- [ ] A TDD worker whose effective environment or project differs from its builder's is unavailable for that assignment and reported as skipped.
- [ ] A writer route off this Mac keeps the run attended until stage 3, stated once next to the existing run-guard check in `T3.md`.
- [ ] One `tests/test_skills.py` test per rule, each shown red first.
- [ ] The report carries the restatement list for route resolution across `skills/`, `README.md`, `GLOSSARY.md` and `docs/` (including `docs/agents/autopilot-routes.md` if present), and the state of each caller of Roles' **Resolution**.
- [ ] `tests/test_skills.py` is green.
