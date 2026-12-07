# 14: Attended pilot: priced cost per accepted task, lower-tier routes against all-Opus

Status: ready-for-human (13 resolved 2026-12-07: both arms use the brief at `d81b00d`, since ticket 12 was reverted)
Category: enhancement
Blocked by: 11; 13 (so the brief version is fixed in both arms)
Weight: Standard. Its result may change default role routes.
Decisions: cost is API list price, with Codex's observed quota (`rate_limits`) reported alongside, since Claude's logs carry no quota field (owner, 2026-12-06)
Stage: 1, token efficiency. Attended pilot: yes. Mac only. It changes no saved route. A route change after it is a `routes set` with the owner's yes.

## Parent

`.scratch/t3-environments/spec.md`, **Token efficiency (draft amendment, 2026-12-06)**

## What to build

Run the same chain in two arms, with the brief version, fixture, base and gates held fixed:

- **All-Opus:** every role on Claude Opus 5.5 (`claude-opus-5-5`), as `inherit-parent` gives today.
- **Tiered:** TDD worker and builder on Sonnet 5.5 (`claude-sonnet-5-5`), small read-only tasks on Haiku 5.5 (`claude-haiku-5-5`), the independent reviewer on Opus 5.5. Escalation at attempt 3 goes to Opus (Roles' **Attempts**), and the arm pays for it.

Use two fixtures, because a trivial fixture flatters a cheap model. One is the ticket 05 clamp fixture. The other replays a merged Standard ticket from this repo's history from its base SHA, with its merged tests as acceptance. Triage picks the ticket. Three chains per arm per fixture, alternating the arms: 12 chains in all. Report the pilot's own spend.

The amendment is the script; quote it in the brief:

> Compare tiers by priced cost: each token class times that model's list price, from the provider's pricing page on the run date, with the source and date recorded. Divide by accepted assignments, counting retries, escalations and abandoned chains.

## Files

This ticket file only. A defect found in 11, 12 or 13 is filed as a new ticket.

## Acceptance criteria

- [ ] A price table: model, uncached input, cache write, cache read and output price, with the source URL and the date read. Prices are not taken from memory. Codex sessions also show their observed quota from `bin/usage`, or `absent`.
- [ ] Per chain and per role: `bin/usage` output, session count, cache writes against reads, attempts and escalations, and `check-result` lines.
- [ ] Per arm and fixture: total priced cost across all attempts divided by accepted assignments, and the median per accepted chain. An absent counter, or an arm with no accepted chain, makes that comparison inconclusive.
- [ ] The comparison against the spec's proposed tier bar, per role, with the n. The report says plainly what was met and what was not.
- [ ] A recommended route per role, applied only on the owner's yes, through `routes set … for this repo`.
- [ ] Stop what you start (ticket 10's procedure).
