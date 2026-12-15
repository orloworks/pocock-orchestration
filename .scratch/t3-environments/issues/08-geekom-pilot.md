# 08: Attended pilot: a Codex builder on Geekom, from a base that exists only on the Mac

Status: resolved (pilot run 2026-12-07; owner attended)
Category: enhancement
Blocked by: 07; the owner signing Codex in on Geekom; the launching thread trusting the run guard hook there (owner's yes, 2026-12-05)
Weight: Standard. The first write on another machine.
Decisions: None
Stage: 2. Attended pilot: yes, the owner attends. Its report gates stage 3's tickets.

## Parent

`.scratch/t3-environments/spec.md`

## What to build

Run the stage 2 pilot with a Codex builder on Geekom (linked in T3 as `agents`), routed explicitly, in a throwaway repo, and write the report below this ticket. The spec's stage is the script; quote it in the brief:

> **Stage 2 — Explicit placement and attended Geekom pilot.** Start with an integration commit available only on the Mac. Verify the effective environment, provider, project, and exact base on Geekom. Disconnect after the worker publishes the candidate and before the Mac fetches it. After the worker session closes, verify the lead fetches the same SHA and opens the check evidence without dispatching another writer. Repeat lost-dispatch recovery while a Geekom assignment may still be live.

## Files

This ticket file only (the report under `## Comments`). A defect found in tickets 06 or 07 is filed as a new ticket here, not fixed in the pilot.

## Acceptance criteria

- [x] Before dispatch: Codex is signed in on Geekom and the run guard hook is trusted there; the report says who did each and when.
- [x] The integration commit exists only on the Mac at start; dispatch reports the effective environment, provider and project, and the worker reports the exact base on Geekom before editing.
- [x] The connection drops after the candidate is published and before the Mac fetches it; after the worker session closes, the lead fetches the same SHA and opens the check evidence, and no other writer is dispatched.
- [x] Lost-dispatch recovery (ticket 03) repeated while the Geekom assignment may still be live: recovered or parked with retries and fallback held, no second writer.
- [x] The report lists each step with its evidence (environment ID, task IDs, SHAs, `check-result` lines), each defect and the ticket filed for it, and what stage 3's tickets need to cover.
- [x] Stop what you start, on both machines: every thread settled, throwaway checkouts removed without force, `cc-done` exit 0 on the Mac.

- 2026-12-07, before-dispatch state. The owner signed Codex and gh in on Geekom (2026-12-06). The launching thread trusted only the run guard hook there through the Codex app-server (key `pre_tool_use:0:0`, 2026-12-07 00:48 UTC). Codex block check, 01:40 UTC: PASS. A fresh `codex exec` in a throwaway repo with no remote and the guard on was refused by the PreToolUse hook with `hard stop [force-push]`; the guard was turned off and the repo deleted afterwards. Caveat: the attempted command carried a trailing argument, so it was still a force push and still matched. This proves `codex exec` on Geekom; a Codex delegate launched through T3 is stage 3's check.

- 2026-12-07, pilot report (lead: thread "Fable Autopilot Loop Reliability" on the Mac).
  1. **Base only on the Mac.** The lead committed `9dda533` in a throwaway Mac worktree. `git branch -r --contains` and `git ls-remote origin` both showed 0 hits. Following ticket 07's rule, the lead then pushed it to `refs/autopilot/pilot-08-builder-1/base` and read it back.
  2. **Target validated in the selected environment (ticket 06).** `orchestrator_capabilities` for environment `agents` (`5b275e2a…`) listed Codex `gpt-6.2-sol` with `reasoningEffort` medium. The dispatch carried environment `agents`, project `mcp:7cf0c14d…`, provider `codex`, and request ID `pilot-08-builder-1`. The assignment record had `remote: true` and `tdd_required: false`.
  3. **Base verified on Geekom before editing.** The worker reported "The detached worktree is at `9dda53388dfb…` on hostname `agents`. It matches the assigned base."
  4. **Lost-dispatch recovery while the assignment was live (ticket 03).** The lead read its own thread's activity, found the running subagent node with request ID `pilot-08-builder-1` and the Codex target, and adopted it. It did not relaunch, and no second writer started.
  5. **Disconnect.** The owner declined taking Geekom offline because other work runs there. The substitute: once the candidate was published (the worker printed `PUSHED e7ed6c6…`, and the lead saw the ref on GitHub at 02:35:09 UTC), the lead cancelled the worker session at 02:35:14, during the worker's 15-minute wait and before any result was returned. This tests the lead side of a lost session. It does not test a network drop on Geekom itself.
  6. **Lead without the worker session.** At 02:35:18 the lead fetched the ref: `e7ed6c66f502780dab30a9ec228ed6d25381cb9b`, matching the published SHA, with parent `9dda533` and only the two allowed files changed. The lead reran the brief's check on the Mac at that SHA, which ran 2 tests with exit 0. It built the result from that evidence; `check-result` printed `accepted completed` (exit 0). No other writer was dispatched.
  7. **Defects filed.**
     - [16](16-linked-environment-delegate-has-no-worktree-isolation.md): a linked-environment delegate cannot use worktree isolation, so the brief had to create the worktree.
     - [17](17-remote-machine-git-identity-in-setup.md): Geekom has no git commit identity, and the worker supplied one for its commit.
  8. **Cleanup.**
     - Both refs are deleted on origin (0 left).
     - The Mac worktree was removed without force.
     - The Geekom worker worktree (`e7ed6c6`, clean) was removed without force. The Geekom project checkout is unchanged on `autopilot/t3-routing-followups`.
     - No `sleep 900` is left running.
     - Two Codex host processes remain on Geekom (`codex app-server`, `codex-code-mode-host`). They look like T3's own Codex provider host, not the pilot, so they were left alone.
  9. **What stage 3's tickets need to cover.**
     - A real network drop on Geekom, or an owner-approved substitute.
     - The run guard proven through a Codex delegate launched by T3 (Codex itself on Geekom is proven: 01:40 PASS).
     - Tickets 16 and 17.
     - Owner's go or no-go for stage 3.
