# 16: A writer delegated to a linked environment gets no worktree of its own

Status: resolved (reviewed 2026-12-07; F1 and N1-N3 fixed by the lead)
Category: bug
Blocked by: None
Stage: 3. Found by the ticket 08 pilot.

## Parent

[`08-geekom-pilot.md`](08-geekom-pilot.md)

## What happened

In the ticket 08 pilot, the lead dispatched the Geekom builder with worktree isolation. T3 rejected it: "A task in a linked environment runs in that project's checkout; isolation "worktree" is not supported there." Without isolation, the remote writer shares the project checkout with every other delegate on that machine. In the pilot, the brief told the worker to create and work in its own detached worktree, and that worked. But T3.md doesn't say this, so a builder that edits the project checkout directly would collide with concurrent work.

## What to decide

T3.md either says that a remote writer's brief must tell the worker to create its own worktree under `.claude/worktrees/<assignment ID>` from the base ref, and that the lead removes that worktree at **Finish**, or it says to launch remote writers with `t3_thread_launch` and a worktree workspace strategy. A test pins whichever is chosen.

## Acceptance criteria

- [x] T3.md says in one line that T3 does not offer worktree isolation for a delegate in a linked environment, and a remote writer's brief tells the worker to fetch the base ref and work in its own detached worktree under `.claude/worktrees/<assignment ID>`, leaving the checkout's own branch and files untouched (`skills/autopilot/T3.md`, **Plan and build**).
- [x] The lead removes that worktree at **Finish**, after the candidate is verified, without force (`skills/autopilot/T3.md`, **Finish**).
- [x] Tests pin both (`tests/test_skills.py`: `test_t3_remote_writer_brief_has_the_worker_make_its_own_detached_worktree`, `test_t3_finish_has_the_lead_remove_the_remote_writer_worktree_after_verifying`).

## Comments

- 2026-12-07, builder. Took the option the pilot proved (the worker's own detached worktree), not `t3_thread_launch`. `isolation=worktree` is now requested only for a builder that is not a remote writer. Both tests were red, then green.

- 2026-12-07, review N4 (standing, pre-existing): the security and review delegates in T3.md **Plan and build** still ask for worktree isolation, which a linked environment rejects. It matters only once a reviewer is routed off the Mac; stage 3 covers it.
