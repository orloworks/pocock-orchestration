# 16: A writer delegated to a linked environment gets no worktree of its own

Status: needs-triage
Category: bug
Blocked by: None
Stage: 3. Found by the ticket 08 pilot.

## Parent

[`08-geekom-pilot.md`](08-geekom-pilot.md)

## What happened

In the ticket 08 pilot, the lead dispatched the Geekom builder with worktree isolation. T3 rejected it: "A task in a linked environment runs in that project's checkout; isolation "worktree" is not supported there." Without isolation, the remote writer shares the project checkout with every other delegate on that machine. In the pilot, the brief told the worker to create and work in its own detached worktree, and that worked. But T3.md doesn't say this, so a builder that edits the project checkout directly would collide with concurrent work.

## What to decide

T3.md either says that a remote writer's brief must tell the worker to create its own worktree under `.claude/worktrees/<assignment ID>` from the base ref, and that the lead removes that worktree at **Finish**, or it says to launch remote writers with `t3_thread_launch` and a worktree workspace strategy. A test pins whichever is chosen.
