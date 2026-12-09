# 04: The builder reproduces the TDD worker's red in the shared checkout before editing production code

Status: resolved (audit of 3953725, 2026-12-06)
Category: enhancement
Blocked by: 03 (shares `## Roles` and `T3.md`)
Weight: Lite. Two rules on an existing handoff, with clear criteria.
Decisions: None
Stage: 1. Attended pilot: no (ticket 05 exercises it).

## Parent

`.scratch/t3-environments/spec.md`

## What to build

The TDD worker records its test and the expected failure, and the builder reproduces that failure in the same checkout before it edits production code, so a red test lost in the handoff can't pass as green. A route override that can't share the builder's checkout is unavailable for that assignment. The spec's decision is the contract; quote it in the brief:

> Preserve ADR-0001's shared builder/TDD checkout, independent review, retry and fallback policy, and single orchestrator. An override that cannot honor checkout sharing is unavailable for that assignment. The TDD worker records the test and its expected failure. The builder reproduces that failure in the shared checkout before editing production code.

Story 7, and the comment's false pass "a TDD red test lost in the checkout handoff".

## Files

`skills/autopilot/SKILL.md` (`## Roles` **TDD worker**), `skills/autopilot/T3.md` (**Plan and build**, the TDD worker paragraph), `skills/autopilot/bin/check-result` and `tests/test_check_result.py` (the TDD worker's result names the test and its expected failure; ticket 02 built the field), `tests/test_skills.py`.

## Acceptance criteria

- [ ] Roles' **TDD worker** says the TDD worker records the test and its expected failure, and the builder reproduces that failure in the shared checkout before editing production code.
- [ ] `T3.md` marks a TDD worker route unavailable for the assignment when it can't share the builder's checkout, and reports it the way a skipped preference is reported today.
- [ ] `check-result` holds a TDD worker result that lacks the test or the expected failure, and a builder result that lacks the reproduced failure; each new exit path has a test.
- [ ] One `tests/test_skills.py` test per rule, each shown red first.
- [ ] The report carries the restatement list for the TDD handoff across `skills/`, `README.md`, `GLOSSARY.md`, `docs/` and ADR-0001, and the state of each caller of Roles' **TDD worker**.
- [ ] `tests/test_skills.py` and `tests/test_check_result.py` are green.

## Comments

- Roles' **TDD worker** and the T3 builder/TDD handoff are edited. The worker returns the test and expected failure. The version 1 checker requires a builder to return reproduced failure evidence when the lead's record requires TDD.
- Restatements. Build's **Build** and **Report**, Roles' **Claude native** and **Review**, T3's stage routing, the README and how-it-works build diagrams and ticket flow, the glossary's Builder, the reference's TDD route, and ADR-0001's shared-checkout, implementation, and review paragraphs stand. Build and Claude-native dispatch use Roles' reproduction rule. T3 also checks checkout-sharing capability and validates the result. Review still checks that the final diff preserves the worker's test.
- Verification. The new assertions failed before the edits and then passed in the 457-test targeted suite. The uncommitted red handoff on a live T3 checkout is covered by ticket 05.
