# 02: The owner talks in one thread, and the run thread's title shows its state

Status: open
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

- [ ] Launch names the owner thread's rename and the run thread's title with state, and the resume search still finds an old lead by prefix.
- [ ] **Owner's thread** says the owner talks only there or on the parent issue.
- [ ] The lead updates the title on each state change (the four states named) and settles its thread at the end.
- [ ] One test per rule in `tests/test_skills.py`, each shown red first.
- [ ] Restatement list returned.
- [ ] `tests/test_skills.py` is green.
