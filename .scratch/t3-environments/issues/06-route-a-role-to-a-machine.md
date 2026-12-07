# 06: A route can name a T3 environment and project, and dispatch shows where each delegate runs

Status: resolved (reviewed 2026-12-06; F1 and N1 fixed, N2 standing)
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

- [x] Roles' **Resolution** says a route may carry an optional T3 environment and project, resolved with the same precedence; a route without them behaves as today.
- [x] `T3.md` runs capability discovery for the selected environment, validates the effective target there, passes `target.environmentId` and `target.projectId` to `delegate_task`, and reports the effective environment, project and provider at `routes show` and each dispatch.
- [x] A TDD worker whose effective environment or project differs from its builder's is unavailable for that assignment and reported as skipped.
- [x] A writer route off this Mac keeps the run attended until stage 3, stated once next to the existing run-guard check in `T3.md`.
- [x] One `tests/test_skills.py` test per rule, each shown red first.
- [x] The report carries the restatement list for route resolution across `skills/`, `README.md`, `GLOSSARY.md` and `docs/` (including `docs/agents/autopilot-routes.md` if present), and the state of each caller of Roles' **Resolution**.
- [x] `tests/test_skills.py` is green.

## Comments

### 2026-12-06 — Built (builder)

Roles' **Resolution** gains the optional environment and project (SKILL.md). `T3.md` gains the discovery and validation paragraph with `target.environmentId` and `target.projectId`, the reported environment and project at dispatch and `routes show`, the TDD worker rule (folded into the existing checkout-sharing sentence), and the attended rule for a writer off this Mac beside the run-guard check. Five prose-pin tests in `tests/test_skills.py` (`t3-environments 06` block), each shown red first. No change to Ask, D8 or D12.

Restatement list (rule: route resolution and route contents):
- `skills/autopilot/SKILL.md` Roles **Resolution** — edited.
- `skills/autopilot/T3.md` opening report line, new environment paragraph, run-guard sentence, Route editor `routes show` row, TDD dispatch sentence — edited.
- `docs/reference.md` Routes definition — edited. Its three layers and role list — standing.
- `GLOSSARY.md` **Role route** — edited.
- `docs/agents/autopilot-routes.md` — not present in this repo. `docs/reference.md` row for it (repo overrides only) — standing.
- `README.md` `routes` row and `--builder`/`--judge` lines — standing (no environment claim).
- `docs/how-it-works.md` roles-and-routes line, ADR-0001 routes-file paragraph — standing.
- `SKILL.md` `/autopilot routes` section (cites T3's route editor) and setup's seed table — standing; the seed has no environment column and a route without one dispatches as before.
- Callers of Roles' **Resolution**: T3.md opening, Route editor and **Stage routes** (stage overrides inherit a role's effective target, environment and project included) — standing; `routes set` for an environment or project validates against that environment's capabilities through the existing "Validate the target and options" sentence — standing.
