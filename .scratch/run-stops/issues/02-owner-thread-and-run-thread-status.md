# 02: The owner talks in one thread, and the run thread's title shows its state

Status: resolved (reviewed and rechecked 2026-12-07; F1, F2, N1, N2 and the recheck's F1 and N1 fixed by the lead; gated on agents at ac51ac5, 771 passed, exit=0)
Category: enhancement
Blocked by: None
Weight: Lite. Launch's **T3** start and **Owner's thread**, T3.md.
Decisions: Spec decision 3.

## Parent

[`../spec.md`](../spec.md)

## What to build

Quote spec decision 3; it is the contract.

- `skills/autopilot/SKILL.md`, launch's **T3** start: the owner's thread renames itself `<repo> · owner` (T3's thread-update tool); the launch title stays `autopilot run <run id>` and the lead appends ` · <state>`. The resume search still matches `autopilot run <run id>`.
- **Owner's thread**: the owner talks only here or by 👍 on the parent issue; nobody types in the run thread.
- The run's lead (run's **First turn**, checkpoints, **Stop**): updates its title on each state change, and settles its own thread at the end.
- `skills/autopilot/T3.md`: name the title update and the settle where it lists the lead's T3 calls.
- Restatements in `README.md`, `docs/`.

## Acceptance criteria

- [x] Launch names the owner thread's rename and the run thread's title with state, and the resume search still finds an old lead by prefix.
- [x] **Owner's thread** says the owner talks only there or on the parent issue.
- [x] The lead updates the title on each state change (the four states named) and settles its thread at the end.
- [x] One test per rule in `tests/test_skills.py`, each shown red first.
- [x] Restatement list returned.
- [x] `tests/test_skills.py` is green.

## Comments

- 2026-12-07, builder:

Built on `run-stops/build`. Launch's **T3** start renames the launching thread `<repo> · owner` with `t3_thread_update`, searches for the title prefix `autopilot run <run id>` on a resume, keeps the launch title and says the lead appends ` · <state>`. **Owner's thread**: the owner talks only there or with a 👍 on the parent issue; nobody types in the run thread. Run's **First turn** names the four states and the update on each state change; run's **Stop** sets the final state and settles the lead's own thread with `t3_thread_organize`. `T3.md` Unattended run names both calls. README, `docs/` and `GLOSSARY.md` restatements stand (none contradicts). New tests: `test_launch_t3_renames_the_owners_thread_and_finds_an_old_lead_by_title_prefix`, `test_owners_thread_is_the_only_place_the_owner_talks`, `test_run_first_turn_keeps_the_t3_title_on_the_runs_state`, `test_run_stop_settles_the_leads_own_thread`, `test_t3_unattended_run_names_the_title_update_and_the_settle`. No existing test pinned the old wording.

- 2026-12-07, lead. Owner's ruling: the owner's thread is titled `master · <repo>`, not `<repo> · owner`.
