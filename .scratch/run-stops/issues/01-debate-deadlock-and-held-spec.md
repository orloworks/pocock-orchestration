# 01: A debate deadlock applies the charter's escalate line, and an open entry holds only its own tickets

Status: open
Category: bug
Blocked by: None
Weight: Lite. Two rules in Ask and plan's **End**.
Decisions: Spec decisions 1 and 2.

## Parent

[`../spec.md`](../spec.md)

## What to build

Quote spec decisions 1 and 2; they are the contract.

- `skills/autopilot/SKILL.md`, Ask, **debate**: replace "After the third round without consensus the question follows the `human` tier" with decision 1.
- `skills/autopilot/SKILL.md`, plan's **End**: decision 2.
- Charter template comment and any sentence restating either rule (grep `third round`, `hold `to-spec``, `blocks the frontier`, `no unit is takeable`, across `skills/`, `README.md`, `GLOSSARY.md`, `docs/`).

## Acceptance criteria

- [ ] **debate** states the round-three outcome as decision 1, including that a re-size's round-three outcome is unchanged.
- [ ] Plan's **End** states decision 2, including the whole-spec exception.
- [ ] One test per rule in `tests/test_skills.py`, each shown red first. Existing tests that pin the old wording are updated, named in the report.
- [ ] Restatement list returned.
- [ ] `tests/test_skills.py` is green.
