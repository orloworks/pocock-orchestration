# 15: `usage` finds a Codex child that was not forked, and stops counting later sessions as candidates

Status: resolved (merged with 2bab368, 2026-12-07)
Category: bug
Blocked by: None
Weight: Small. One executable in `skills/autopilot/bin/` and its test.
Decisions: None
Stage: 1, token efficiency. Measurement only.

## Parent

`.scratch/t3-environments/spec.md`, **Token efficiency (draft amendment, 2026-12-06)**. Found by ticket 11's baseline (see its `## Comments`).

## What to build

Two faults in `skills/autopilot/bin/usage` seen on the 2026-12-05 pilot logs:

- A Codex native child spawned without a copy of its parent's history, whose brief does not name its own assignment ID, is never a candidate, though it returns the result. `mac-pilot-clamp-tdd-20261205` exits 2 with "no session starts"; `mac-pilot-format-rerun-tdd-20261205` exits 2 with "2 sessions start, none returns". The child is linked to its parent only by `session_meta.parent_thread_id`. A session whose own assistant text returns the ID as its first result key, and whose parent is a candidate, should be a candidate too.
- `candidates` has no time bound. Any later session whose first turn names the ID is listed, including a measurement session reading the logs, so charging every candidate over-charges. Bound it: a candidate starts no later than the matched session's last record.

Not in scope: a lead that quotes a worker's result still makes the ID ambiguous (exit 2, then `--session`). That is the documented limit.

## Files

`skills/autopilot/bin/usage`, `tests/test_usage.py`, `tests/fixtures/usage/`.

## Acceptance criteria

- [ ] A synthetic unforked Codex child that names no ID in its first turn but returns it, under a parent that is a candidate, resolves to the child.
- [ ] A session that starts after the matched session's last record is not listed in `candidates`.
- [ ] Both pilot IDs above resolve, or exit 2 naming the right files. Report exit codes and basenames only.
- [ ] Each new exit path has a one-line message and a test (CLAUDE.md).
