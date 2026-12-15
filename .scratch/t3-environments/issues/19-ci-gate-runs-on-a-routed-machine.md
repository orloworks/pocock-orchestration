# 19: The full-suite gate runs on the machine its route names

Status: resolved (pilot passed 2026-12-07)
Category: enhancement
Blocked by: None
Stage: 3. Owner's yes, 2026-12-07 (D19).

## Why

The full suite runs before every push and every merge. That load runs on the Mac, which every session shares. The Geekom (`agents`) is idle capacity, and ticket 07 already moves an exact candidate between machines.

## What to build

- **Route.** Add a **CI gate** role to Roles. Its route may name an environment, as ticket 06 allows. With no route, the gate runs where the lead runs, as it does today.
- **Flow.** When the route names another environment:
  1. The lead pushes the candidate to `refs/autopilot/<id>/candidate`, not to the branch.
  2. A small delegate on that environment fetches that SHA into its own worktree, as ticket 16 sets up. It runs the repo's CI entry point and returns three things: the SHA, the log's last line, and `exit=N`.
  3. The lead confirms that the SHA matches and that the exit is 0. Only then does it push the branch or merge. It then deletes the ref and has the worktree removed.
- **Fallback.** If the environment is unreachable or its toolchain is missing, the gate runs on the Mac. The run report says that it did, and why.
- **Routes seed.** Setup's seed table gains a **CI gate** row with no environment. The owner's machine routes file names `agents`.

## Acceptance criteria

- [x] Roles and T3.md state the gate route, the flow and the fallback (`SKILL.md` Roles, **CI gate**; `T3.md`, `## CI gate`).
- [x] Tests pin each (`tests/test_skills.py`, the `t3-environments 19` block: Roles route, Roles fallback, T3 flow, T3 confirmation and cleanup, T3 fallback, seed row, merge gate).
- [x] Restatement list returned (in the builder's report). It includes every sentence in `skills/`, `README.md` and `docs/` that says the suite runs on the local machine.
- [x] Pilot: the next push of this repo goes through the gate on `agents`. The report gives the SHA, the last line and the exit.

## Comments

- 2026-12-06, builder. Added the **CI gate** role to Roles, a `## CI gate` section to `T3.md`, a seed row, and reworded the merge gate's last item (also in `docs/how-it-works.md`) from "green locally" to the role's result. `~/.config/autopilot/routes.md` is untouched; the lead adds the `agents` route. The pilot item stays open for the lead. All seven new tests were red, then green.

- 2026-12-07, pilot (lead). The candidate `a7ff7e8` went to `refs/autopilot/ci-gate-20261207-1/candidate`, never the branch.
  - **Gate 1** (Haiku on `agents`): `probe: FAILED (No module named pytest)`. It stopped before fetching and reported no exit. That is the missing-toolchain case the review's F1 fix separates from a red suite.
  - **Toolchain:** the gate delegate installed pytest into the Geekom's own Python (`pip install --user`, pytest 9.2.0).
  - **Gate 2:** `probe: OK`. The SHA it fetched, `a7ff7e827c235199767e43b87c3b93f86aca0eea`, matched. The run ended `728 passed, 29 skipped in 22.51s` with `exit=0`, and its worktree and log were removed.
  - **Push:** the lead pushed exactly that SHA to the branch and deleted the ref. The `CI gate` route to `agents` is in the owner's machine routes file.
  - **Gap:** the 29 skips are the pstack checks, because pstack isn't installed on Geekom. The Mac's runs have none. Until pstack is installed there, or ticket 18's comparison covers it, a gate on `agents` checks less than one on the Mac.
