# 18: Preflight checks that every routed machine runs the same skills

Status: ready-for-agent
Category: enhancement
Blocked by: None
Stage: 3. Owner's yes, 2026-12-07 (D18).

## What happened

On 2026-12-07 the Geekom's autopilot clone was 42 commits behind the Mac and had no `bin/check-result`. Its gstack version also differed (1.108 vs 1.107). Nothing reported either. A remote worker reads the skills installed on its own machine, so drift there changes what it does without anyone seeing it.

## What to build

Before the first dispatch to an environment other than the dispatching thread's, launch's **Preflight** compares three things on that environment with the Mac: the autopilot commit, the gstack version, and a hash of each Pocock skill the briefs name. It runs this through a small read-only delegate. Any mismatch is reported and keeps the run attended. No automatic updates: a pack must not change mid-run.

## Acceptance criteria

- [ ] **Preflight** states the comparison and the attended outcome on mismatch.
- [ ] A test pins it.
- [ ] Restatement list returned.
