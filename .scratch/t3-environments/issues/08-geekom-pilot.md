# 08: Attended pilot: a Codex builder on Geekom, from a base that exists only on the Mac

Status: ready-for-human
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

- [ ] Before dispatch: Codex is signed in on Geekom and the run guard hook is trusted there; the report says who did each and when.
- [ ] The integration commit exists only on the Mac at start; dispatch reports the effective environment, provider and project, and the worker reports the exact base on Geekom before editing.
- [ ] The connection drops after the candidate is published and before the Mac fetches it; after the worker session closes, the lead fetches the same SHA and opens the check evidence, and no other writer is dispatched.
- [ ] Lost-dispatch recovery (ticket 03) repeated while the Geekom assignment may still be live: recovered or parked with retries and fallback held, no second writer.
- [ ] The report lists each step with its evidence (environment ID, task IDs, SHAs, `check-result` lines), each defect and the ticket filed for it, and what stage 3's tickets need to cover.
- [ ] Stop what you start, on both machines: every thread settled, throwaway checkouts removed without force, `cc-done` exit 0 on the Mac.

- 2026-12-07, before-dispatch state. The owner signed Codex and gh in on Geekom (2026-12-06). The launching thread trusted only the run guard hook there through the Codex app-server (key `pre_tool_use:0:0`, 2026-12-07 00:48 UTC). Codex block check, 01:40 UTC: PASS. A fresh `codex exec` in a throwaway repo with no remote and the guard on was refused by the PreToolUse hook with `hard stop [force-push]`; the guard was turned off and the repo deleted afterwards. Caveat: the attempted command carried a trailing argument, so it was still a force push and still matched. This proves `codex exec` on Geekom; a Codex delegate launched through T3 is stage 3's check.
