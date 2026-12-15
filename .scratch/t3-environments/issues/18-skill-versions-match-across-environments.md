# 18: Preflight checks that every routed machine runs the same skills

Status: resolved (reviewed 2026-12-07; F1 and N1-N4 fixed by the lead)
Category: enhancement
Blocked by: None
Stage: 3. Owner's yes, 2026-12-07 (D18).

## What happened

On 2026-12-07 the Geekom's autopilot clone was 42 commits behind the Mac and had no `bin/check-result`. Its gstack version also differed (1.108 vs 1.107). Nothing reported either. A remote worker reads the skills installed on its own machine, so drift there changes what it does without anyone seeing it.

## What to build

Before the first dispatch to an environment other than the dispatching thread's, launch's **Preflight** compares three things on that environment with the Mac: the autopilot commit, the gstack version, and a hash of each Pocock skill the briefs name. It runs this through a small read-only delegate. Any mismatch is reported and keeps the run attended. No automatic updates: a pack must not change mid-run.

## Acceptance criteria

- [x] **Preflight** states the comparison and the attended outcome on mismatch (`skills/autopilot/SKILL.md`, launch's **Preflight**, the bullet beginning "Before the first dispatch to an environment").
- [x] A test pins it (`tests/test_skills.py`: `test_preflight_compares_each_other_environments_skills_with_the_mac`, `test_preflight_version_mismatch_keeps_the_run_attended_and_updates_nothing`).
- [x] Restatement list returned (in the builder's report).

## Comments

- 2026-12-06, builder. Added one Preflight bullet. The mismatch outcome is a Preflight miss, so run's **First turn** stops and reports it, and an attended launch reports it and waits for the owner to update that machine. Both tests were red, then green. README and how-it-works diagrams gained "skill versions per environment".
