# 17: Setup checks for a commit identity on every machine that runs a writer

Status: resolved (reviewed 2026-12-07; F1 and N1-N3 fixed by the lead)
Category: bug
Blocked by: None
Stage: 3. Found by the ticket 08 pilot.

## Parent

[`08-geekom-pilot.md`](08-geekom-pilot.md)

## What happened

The Geekom builder in the ticket 08 pilot found that git had no commit identity on that machine, so it supplied one for that single commit. Each worker picking its own identity means commits on the same run can carry different authors, and an unattended worker might stop instead.

## What to build

Setup's machine checks report a missing `user.name` or `user.email` for each environment a writer route names, and the owner sets them. Leave the values to the owner; the check reports only whether each one is set.

## Acceptance criteria

- [x] Setup's **Packs** step reports, for each environment a writer route names, whether git `user.name` and `user.email` are set: yes or no, never the values. The owner sets them (`skills/autopilot/SKILL.md`, **Git identity, once per machine**).
- [x] Under T3 the check runs on the remote machine through a small read-only delegate (same line).
- [x] A test pins the line (`tests/test_skills.py`: `test_setup_reports_git_identity_per_writer_environment_without_values`).

## Comments

- 2026-12-07, builder. Added as a once-per-machine bullet next to the run guard check. The test was red, then green.
