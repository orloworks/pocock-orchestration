# 10: Verify Mac pilot cleanup from Codex

Status: resolved
Category: bug
Blocked by: None
Weight: Lite. Make the pilot's cleanup evidence usable from its selected harness.

## Parent

[`05-mac-codex-pilot.md`](05-mac-codex-pilot.md)

## What happened

The pilot threads settled and Git removed the writer worktree without force. The directory was gone and Git's worktree registry listed only the fixture root. T3 still returned the removed path. The prescribed `cc-done` command exited 3 with `not running inside a Claude session` when invoked from Codex.

## Acceptance criteria

- [x] Define and exercise a supported read-only process check for the attended Codex pilot.
- [x] Reconcile T3's worktree listing with Git and the filesystem after ordinary removal. Document the evidence if T3 retains a settled thread's former path.

## Comments

- 2026-12-05. The Codex rerun used scoped lsof, followed by Git and filesystem checks. Each rerun worktree was removed without force. T3 initially retained the prior path and later reconciled all three candidate branches to no attached worktree. See the [pilot report](05-mac-codex-pilot.md).
