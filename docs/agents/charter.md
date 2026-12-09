# Charter · Dogfood a simpler Autopilot

## Destination

An owner can give Autopilot an ambiguous product brief, approve a short charter, and return to working software with evidence of what passed, what needs a person, and what the run learned. Use this change to test three ways of delivering the same work. Promote the candidate as the long-run default if the agreed benchmark criteria pass.

## Users and jobs

The owner sets the outcome, the cut line and the run's authority. A fresh orchestrator can pick up the approved charter, coordinate several PRs across Claude and Codex, and recover interrupted work. A maintainer can reproduce the comparison and tell when stock Claude is the better choice.

## Features and design direction

- **Must** give charter creation its own high-reasoning planning session. Ask only about choices that change scope, completion or authority. Use Pocock's deeper interview or a Wayfinder decision when a consequential choice warrants it. For an app, capture its essential journey, a realistic near miss and the design direction. Explore a pivotal interaction with a prototype when needed.
- **Must** give the orchestrator discretion to split and route work. Preserve Pocock's building, TDD and review expertise and gstack's UX and running-app checks. Keep planner, lead, builder, tester and reviewer responsibilities identifiable. A fresh reviewer on the other harness can send actionable feedback to the writer and verify the repair on its new revision.
- **Must** demonstrate safe interruption and resumption, repository-owned approval tied to the candidate revision, and a retrospective that distinguishes a useful early red test from a late or escaped defect. Route a finding to its actual owner and record how a comparable run could test the improvement.
- **Should** let a routine task finish with fewer handoffs. The owner experience is one short brief up front and a closing report they can act on. An owner-only check stays visible until a person confirms it.

## Success measures

- The existing acceptance-runner regression suite passes.
- From a fresh brief, a real candidate run produces a usable charter and exercises its promised outcome through the running app, including a near miss the owner would reject.
- An interrupted multi-PR run resumes or parks the correct writer, incorporates an independent cross-harness finding, and makes the correct revision-specific approval and retrospective decisions.
- A blind, paired benchmark compares the candidate with frozen current Autopilot and stock Claude Code, and reproduces the promotion or retention decision from all trial outcomes.

## Principles, constraints and autonomy

Correct product behavior and valid authority come first, followed by owner attention, elapsed time and compute. The run may implement an isolated candidate, use configured routes within the recorded trial budget, and merge fixture PRs in disposable repositories. It may promote a qualifying candidate through the repository's normal change and merge gates. The owner authorized conditional promotion. The numerical criteria below are proposed for agreement when the charter PR is merged. A tie, regression or incomplete comparison retains the incumbent. Changes to the success criteria, a higher benchmark budget or broader live authority return to the owner.

**Out of scope.** Production deployments, hosted Claude Approvals, changes to global machine settings during the experiment, and new Ask policy. The repository's Ask freeze, existing hard stops and repository-owned merge policy govern this work. UI design concerns the apps built in the exercise. [Repository rules](../../CLAUDE.md) · [Delegation ADR](../adr/0001-delegate-planning-and-implementation.md) · [Verification ADR](../adr/0002-verify-skill-maintained-only-for-prove.md)

## Parent

[Wayfinder map](../../.scratch/autopilot-dogfood/map.md) · [Benchmark protocol and promotion criteria](autopilot-dogfood-benchmark.md) · [Runnable acceptance list](acceptance.json)
