# 01: A debate deadlock applies the charter's escalate line, and an open entry holds only its own tickets

Status: resolved (reviewed and rechecked 2026-12-07; F1, F2, N1, N2 and the recheck's F1 and N1 fixed by the lead; gated on agents at ac51ac5, 771 passed, exit=0)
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

- [x] **debate** states the round-three outcome as decision 1, including that a re-size's round-three outcome is unchanged.
- [x] Plan's **End** states decision 2, including the whole-spec exception.
- [x] One test per rule in `tests/test_skills.py`, each shown red first. Existing tests that pin the old wording are updated, named in the report.
- [x] Restatement list returned.
- [x] `tests/test_skills.py` is green.

## Comments

- 2026-12-07, builder:

Built on `run-stops/build`. Ask's **debate** now applies the charter's `escalate` line to the arbiter's last ruling after round three, builds any other outcome as `returned` (runner-up filed as a redo ticket), and says a re-size's round-three outcome is unchanged; the surviving objection is quoted once, in the first sentence, so `test_the_debate_bullet_says_the_surviving_objection_once` stands. The re-size paragraph is untouched. Plan's **End**: an open `human` entry holds only its own tickets; a decision the whole spec rests on still holds `to-spec`; the re-size and sixth-entry sentences are unchanged. Restatements edited: `GLOSSARY.md` Debate entry, `docs/how-it-works.md` Ask intro and debate row. New tests: `test_debate_after_the_third_round_applies_the_escalate_line_or_builds_as_returned`, `test_debate_round_three_no_longer_always_follows_the_human_tier_and_costs_at_most_nine_delegates` (replaces the old human-tier test), `test_plan_auto_end_an_open_entry_holds_only_its_own_tickets`, `test_how_it_works_says_a_debate_with_no_consensus_follows_the_escalate_line`. Updated: `test_glossary_debate_sentences_are_pinned_whole`, `test_how_it_works_debate_row_says_up_to_three_rounds_and_with_no_consensus_it_is_returned_or_escalates` (renamed from `..._it_reaches_you`).
