# 21: Launch can start the whole run on a routed environment

Status: open
Category: enhancement
Blocked by: None
Stage: 3. Owner's yes, 2026-12-07.

## Why

Today the run's lead runs on the Mac, and any role routed elsewhere becomes a remote worker, with candidate refs and the attended rule until stage 3. Putting the lead itself on `agents` keeps the lead, its builders, reviewers and CI on one machine and one checkout, so nothing crosses machines and the Mac stays free. Only the owner's `master · <repo>` thread stays where launch ran.

## What to build

- **Route.** Roles gain a **Run lead** row. Its route may name an environment and project (Resolution, as ticket 06 allows). With no environment, the run starts where launch runs, as today.
- **Launch.** When the run lead's route names another environment, launch's **T3** start verifies the repo's project in that environment, runs the resume search there, and calls `t3_thread_launch` with that environment and project. Preflight runs on that environment through a small read-only delegate before the thread starts: the skill-version comparison (ticket 18), the repo's setup check, git identity (ticket 17) and `run-guard.sh status claude` (plus `codex` when routed). Any miss keeps the launch attended and names the fix.
- **"This Mac" becomes "the lead's environment".** A role with no environment on its route runs where the lead runs. A writer is remote, with candidate refs and the attended rule, only when its environment differs from the lead's. The CI gate's fallback is the lead's environment.
- **Guard proof.** Before the lead's first writer dispatch on a non-Mac environment, the lead runs the block check there: with the guard on, a fresh delegate's force push to a remote path that doesn't exist is blocked. Until it passes, the run stays attended. A pass is stage 3's proof for that environment.
- **Owner's thread.** It reads and messages the run thread with that environment's ID; nothing else changes.

## Acceptance criteria

- [ ] Roles has the **Run lead** row and its no-environment default.
- [ ] Launch's **T3** start and **Preflight** state the remote start and the checks run there, and the attended outcome on a miss.
- [ ] T3.md says a role with no environment runs where the lead runs, and a writer is remote only when its environment differs from the lead's; the stage-3 attended rule and the CI gate fallback are restated against the lead's environment.
- [ ] The guard proof is stated with its attended outcome.
- [ ] Owner's thread reads the run thread by its environment.
- [ ] One test per rule in `tests/test_skills.py`, each shown red first.
- [ ] Restatement list returned: every sentence in `skills/`, `README.md`, `GLOSSARY.md`, `docs/` that says "this Mac", "the Mac" or "where the lead runs", each edited or standing.
- [ ] Pilot (lead): relaunch hestia-home with the run lead routed to `agents`; the report gives the guard proof result and the first unit's environment.
