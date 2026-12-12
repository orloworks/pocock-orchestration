# Gemini 4 Neon review

Start with an on-demand second opinion for plans, specs, and diffs. The skill prepares the review prompt, the owner runs it in a browser where Neon is available, and the originating agent checks each finding against the reviewed material. This uses the owner's browser access without requiring Antigravity.

## Autopilot follow-up

Pilot Neon as an opt-in, advisory reviewer during attended planning, after **Architecture** and before **Eng review**. Send the plan draft and the settled decisions needed to check it. Bring back findings that the planner can verify against the goal, charter, decisions, and repository. The existing **Eng review** then reads the amended plan. [Autopilot planning sequence](../../skills/autopilot/SKILL.md#autopilot-plan)

Before adding the pilot, try the skill on three real plans and record whether Neon surfaced a consequential issue the existing review missed and whether the owner found the browser handoff worth the time. Compare both reviewers against the same draft.

An unattended pilot can use the same review brief and evidence checks with an authorized Gemini API route. If access is unavailable, quota is exhausted, or the request times out, record that Neon was unavailable and continue through **Eng review**. [Google's Gemini 4 Neon availability](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/)
