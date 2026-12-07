# Run stops and run threads

Owner's yes, 2026-12-07. Source: the first two product runs (etsy-tv-art 0623, hestia-home-v2 0618) both stopped before building anything. Their own decision reviews proposed fixes 1 and 2 (etsy D6; hestia D13, D15). The **Ask is frozen** condition is met: hestia's final report shows its decision counts (Gated 1, Large 9, Medium 9, Small 1).

## Why

- **Debate deadlock goes to the owner whatever it costs to redo.** A Large decision whose debate has no consensus after the third round always follows the `human` tier (`SKILL.md`, Ask, **debate**). That skips the charter's own `escalate` line (low confidence and hard to reverse → human). Etsy sent a folder layout, a code seam and a grading algorithm to the owner; hestia sent four.
- **One open entry holds the whole spec.** Plan's **End** holds `to-spec` while any open entry blocks the frontier, so no ticket is takeable, and the run stops under (b) with nothing built.
- **The owner can't tell which thread to talk in.** The owner's thread keeps its old title ("Autopilot Setup"), and every run thread looks the same whether it is working, waiting on the owner or done.

## Decisions

1. **Debate after round three.** A debate with no consensus after the third round applies the charter's `escalate` line to the arbiter's last ruling. A low-confidence ruling on a hard-to-reverse decision follows the `human` tier, as today. Any other is built as `returned`: the surviving recommendation is built, the entry quotes the surviving objection, and the runner-up is filed as a redo ticket. The re-size rule's own round-three outcome is unchanged: a re-size never builds as `returned`.
2. **An open entry holds only its own tickets.** In plan's **End**, an open `human` entry no longer holds `to-spec`. The plan writes the spec, publishes as ready the tickets that do not name the entry's decision, and the ones that name it wait for the owner, as live sizing already does for a re-size. A decision that the whole spec rests on (every ticket would name it) still holds the spec. The sixth-entry re-scope rule is unchanged.
3. **One thread for the owner.** The owner talks only in the owner's thread; nobody types in the run thread. At launch the owner's thread renames itself `master · <repo>`. The run thread's title is `autopilot run <run id> · <state>`, where state is `running`, `waiting on you (<entry IDs>)`, `stopped` or `done`, and the lead updates it whenever the state changes. The resume search for an old lead matches the title's `autopilot run <run id>` prefix. When the run ends the lead settles its own thread, so only the owner's thread stays in the owner's list. The owner answers in the owner's thread or with a 👍 on the parent issue; the owner's thread relays it.

## Out of scope

Hestia's D14 (narrow the auth gate) and D16 (map the Quick-Add Must), etsy's D7–D11. They stay as posted on their repos.
