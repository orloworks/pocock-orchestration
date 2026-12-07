# 09: Give each delegate the exact result schema in its portable brief

Status: resolved
Category: bug
Blocked by: None
Weight: Lite. Clarify the contract already enforced by `check-result`.
Stage: 1. Blocks completing the Mac pilot and starting Stage 2.

## Parent

[`05-mac-codex-pilot.md`](05-mac-codex-pilot.md)

## What happened

The Mac pilot's TDD worker first used `complete` and got `check-result: invalid execution status`. The corrected result used `completed` and passed. The builder received a brief asking for a list of actual commands and results, returned `evidence.checks` as command/result objects, and got `check-result: missing or invalid candidate checks`. The checker expects a nonempty list of strings. The lead held the transition before independent review.

## Acceptance criteria

- [x] The portable brief tells every worker, including the nested TDD worker, the exact allowed status values and the types required by `check-result` for its role. Include a concise valid example with command and result in each check string for builder and fixer roles.
- [x] A test pins the worker-facing contract to the checker. Keep rejecting incompatible results so a failed validation still holds the transition.
- [x] Rerun the attended Mac pilot with the revised briefs. The original TDD, builder, and independent review results all pass the checker.

## Comments

- 2026-12-05. The adapter now specifies the exact status values and evidence types. Five documented role examples pass the executable checker in the test suite. The attended Mac rerun accepted the original TDD, builder and independent reviewer results, and review returned CLEAN. See the [pilot report](05-mac-codex-pilot.md).
