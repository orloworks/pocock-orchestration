# 05: Attended pilot: one Codex assignment on this Mac, through the portable handoff

Status: resolved; owner go for Stage 2 given 2026-12-05 (D5: build stages 1 and 2 before the product run)
Category: enhancement
Blocked by: 04
Weight: Standard. An attended run that drops a reply on purpose and must not start a second writer.
Decisions: None
Stage: 1. Attended pilot: yes, the owner attends. It may run before review-debt 35 is fixed because it is attended (spec comment); no unattended Codex writer runs from it.

## Parent

`.scratch/t3-environments/spec.md`

## What to build

Run the stage 1 pilot on this Mac with a Codex delegate, in a throwaway repo, and write the report below this ticket. The spec's stage is the script; quote it in the brief:

> **Stage 1 — Portable handoff and attended Mac Codex pilot.** Run a bounded assignment and independent review without access to the lead's scratch files. Drop the reply after T3 accepts the writer and before the lead records the task ID. Give a replacement lead only the checkpoint. Verify it recovers the original assignment or parks it with retries and fallback held. Include a writer that finishes during the outage and verify recovery returns its existing result. For TDD, exercise the shared checkout handoff with an uncommitted red test and verify the builder reproduces the expected failure.

## Files

This ticket file only (the report under `## Comments`). Any defect found in tickets 02 to 04 is filed as a new ticket here, not fixed in the pilot.

## Acceptance criteria

- [x] A bounded builder assignment and its independent review run on Codex on this Mac from the brief alone; the report shows neither read the lead's scratch files, and both results pass `check-result`.
- [x] The tracker omits the launch reply after T3 accepts the writer. A replacement lead given only the checkpoint recovers the assignment while it is live and holds retries and fallback. No second writer starts.
- [x] A writer that finishes while its receipt is unavailable to the replacement lead. Recovery returns its existing result.
- [x] A TDD worker leaves an uncommitted red test in the shared checkout and the builder reproduces the expected failure before editing production code.
- [x] The report lists each step with its evidence (task IDs, SHAs, `check-result` lines) and the tickets filed for defects.
- [ ] Record the owner's go or no-go for Stage 2.
- [x] Settle every pilot thread and verify that no process has a working directory under the disposable worktree before removing it without force. On Codex use `lsof -a -d cwd +D <worktree>` and require no matches or diagnostics. Confirm removal in Git and on disk. Record any stale path T3 reports for a settled thread.

## Comments

### 2026-12-05 — Attended run

**Outcome.** Live and completed recovery passed. The candidate passed the fixture checks, but the result checker held the assignment before independent review. Stage 2 remains pending a clean Mac pilot and the owner's go or no-go.

- **Placement.** Codex `gpt-6.2-sol` ran on Darwin in a disposable Mac T3 project. Base `c53182891e2e0beacf1b749289f8c7b4728c507a`. Candidate `711a56c2a482f2281c9f5fd5a301d3191328e350`, a direct child touching only `clamp.py` and `test_clamp.py`. The builder and TDD worker reported that they used the brief and fixture and read no lead scratch files. [Autopilot Mac pilot — original lead](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/mcp:launch:117da205c5655be15fccbbad3d3a748b99ab8435bd07594a260557aac010a547)
- **Recovery.** The pilot simulated loss at the tracker boundary by withholding the launch receipt. T3 still recorded it in the original lead's activity. The fresh recovery thread received only the pre-dispatch checkpoint. It matched request `mac-pilot-clamp-writer-20261205` and the saved target, found the original task running, and held retries and fallback. A second turn with a fresh provider context and the same checkpoint retrieved the original completed payload for the same task. One writer was dispatched. [Autopilot Mac pilot — checkpoint recovery](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/mcp:launch:11de8218cfd40db9e8b2ee3aa4c1cf38b15eb4258e841872cf962674303a869a)
- **Shared checkout.** The native TDD worker and builder both ran `python3 -m unittest -v` and observed `AssertionError: 11 != 10`, exit 1, while `test_clamp.py` was uncommitted and `clamp.py` still matched the base. The builder then ran the unittest and five boundary/interior cases at the candidate, exit 0. TDD assignment `mac-pilot-clamp-tdd-20261205`. Writer task `node:delegated-task:command%3Amcp%3A5e4038ce-4982-4f7b-8b0a-71527947ca7f%3Adelegate-task%3Amac-pilot-clamp-writer-20261205`. [mac-pilot-clamp-writer-20261205](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/thread:delegated-task:command%3Amcp%3A5e4038ce-4982-4f7b-8b0a-71527947ca7f%3Adelegate-task%3Amac-pilot-clamp-writer-20261205)
- **Result gate.** TDD first returned `complete` and got `check-result: invalid execution status`, exit 2. The corrected `completed` result returned `check-result: accepted completed`, exit 0. The builder brief asked for a list of actual commands and results without specifying the item type. Its result used objects for `checks`; the checker expects strings. Both leads got `check-result: missing or invalid candidate checks`, exit 2. The lead held the transition before independent review. [Ticket 09](09-portable-result-brief-spells-out-field-types.md)
- **Cleanup.** All three T3 threads are settled. Git removed the writer worktree without force. The path is absent on disk, Git lists only the fixture root, and the candidate remains on the disposable project's branch for evidence. T3 still listed the former path. The scoped `lsof` check returned no working directories under the writer checkout. `cc-done` exited 3 with `not running inside a Claude session`. [Ticket 10](10-mac-pilot-cleanup-proof-on-codex.md)

### 2026-12-05 — Focused rerun

- **Outcome.** The TDD, builder and independent reviewer results all passed unchanged with `check-result: accepted completed`, exit 0. The reviewer returned `CLEAN` for `7631d24ed89340b31f71d0456d8a04f7ca4c96b4` against `c53182891e2e0beacf1b749289f8c7b4728c507a`. The builder reproduced `AssertionError: 11 != 10` before the change and passed the same unittest afterward. The reviewer verified the exact SHA before running the test and six boundary and interior cases. The builder and reviewer used the fixture and their briefs without lead scratch files. [Autopilot Mac pilot — original lead](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/mcp:launch:117da205c5655be15fccbbad3d3a748b99ab8435bd07594a260557aac010a547)
- **Assignments.** The builder task used request `mac-pilot-format-proof-writer-20261205`, with native TDD child `/root/tdd` and assignment `mac-pilot-format-proof-tdd-20261205`. The independent reviewer task used `mac-pilot-format-proof-review-20261205`. The earlier rerun's original `blocked` result passed the format checker and was preserved. Its brief treated the untracked TDD evidence log as a blocker. The final rerun explicitly allowed the evidence log. [mac-pilot-format-proof-writer-20261205](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/thread:delegated-task:command%3Amcp%3Ac8526358-a2ef-4ed7-9e87-e98f32474095%3Adelegate-task%3Amac-pilot-format-proof-writer-20261205) · [mac-pilot-format-proof-review-20261205](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/thread:delegated-task:command%3Amcp%3Ac8526358-a2ef-4ed7-9e87-e98f32474095%3Adelegate-task%3Amac-pilot-format-proof-review-20261205)
- **Cleanup.** The leads and all delegate threads settled. The scoped `lsof` check returned no working directories or diagnostics. Both rerun worktrees were removed without force. The earlier rerun's evidence log was preserved. Git and T3 now list only the fixture root checkout. The candidate branch remains available in the disposable fixture repo. Stage 2 awaits the owner's decision.

### 2026-12-05 — Bidirectional Claude and Codex T3 pilot

- **Claude → Codex.** On the Mac, a Claude Fable `claude-fable-5-2` lead dispatched the Codex `gpt-6.2-sol` builder through T3 with worktree isolation. The base was `c53182891e2e0beacf1b749289f8c7b4728c507a`. [Attended Mac pilot — Claude and Codex both directions](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/mcp:launch:1712e94f17578010f17504d46d29050758ac04028c671d1fbcec284257678dbb) · [cross-mac-claude-codex-builder-20261205 fix clamp() bounds](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/thread:delegated-task:command%3Amcp%3A93fbdf3a-5c1b-49be-9077-a784731919ef%3Adelegate-task%3Across-mac-claude-codex-builder-20261205)
- **Codex → Claude.** The Codex builder dispatched Claude Sonnet `claude-sonnet-5-5` through T3 with shared isolation. T3 confirmed the Codex parent and the identical worktree path. Sonnet left the regression test uncommitted. Codex reproduced `AssertionError: 11 != 10` before editing production code, then passed the test after the fix. [cross-mac-codex-claude-tdd-20261205](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/thread:delegated-task:command%3Amcp%3A722c85f9-38d2-492e-9fbe-5c47f8ae65dc%3Adelegate-task%3Afca8d3de-75be-45aa-ae7c-92acb2c693ea)
- **Independent review.** The Claude lead dispatched a fresh Codex reviewer through T3. It ran the regression against the exact candidate `7c05337d9d4e225a7e455bdedc146e72919e1d07` and returned `CLEAN`. The T3 thread records confirm the executed models for all three delegate runs. The original TDD, builder and reviewer results each passed the checker directly from their threads with `check-result: accepted completed`, exit 0. [cross-mac-claude-codex-review-20261205 review clamp candidate](t3-thread://v2/9643762f-29eb-4e2c-baa2-bf2aebf63957/thread:delegated-task:command%3Amcp%3A93fbdf3a-5c1b-49be-9077-a784731919ef%3Adelegate-task%3Across-mac-claude-codex-review-20261205)
- **Cleanup and scope.** The four threads settled. The scoped process check found no working directories or diagnostics, and the shared worktree was removed without force. Git and T3 list only the fixture root checkout. The candidate remains on a local fixture branch. Lost-receipt recovery was proven in the earlier Codex-led pilot. This run exercised the bidirectional Mac route.
