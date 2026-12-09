# A simpler Autopilot compared with current Autopilot and vanilla Claude

## Destination

An owner can give Autopilot an ambiguous product brief, approve a short charter, and return to working software with evidence of what passed, what needs a person, and what the run learned. Use this change to test three ways of delivering the same work. Promote the candidate as the long-run default if the agreed benchmark criteria pass.

## Notes

[Owner charter](../../docs/agents/charter.md) · [Three-arm protocol and proposed thresholds](../../docs/agents/autopilot-dogfood-benchmark.md). The owner authorized promotion conditional on meeting the agreed criteria. The charter PR fixes those criteria for the pilot. Pick the next decision when it affects a ready slice. Autopilot can resolve questions the charter delegates, including technical prototype choices.

The charter walkthrough starts with a brief, follows an independently checked delivery and ends with a scored disposition. Four likely decisions exercise its boundaries:

- An ambiguous booking flow changes who can confirm a reservation. The planner asks a focused question or tries a prototype. The owner settles the product promise.
- A reviewer finds that the coordinator sees a different result from the member. The writer repairs it and a fresh check on the new revision supplies evidence.
- The candidate is faster but accepts a stale approval. Retain the incumbent and send the case to the approval tests.
- Every agreed gate passes. The run may promote through the ordinary repository merge path. A request to weaken a threshold goes back to the owner.

## Decisions so far

[Candidate routing](issues/02-candidate-route.md) adds an isolated skill with explicit charter, run and resume commands. The installed workflow remains the control.

## Not yet specified

Which orchestration steps earn their cost may differ across task classes. Use the trial and retrospective evidence before proposing where to simplify further.

## Out of scope

Production deployments and changes to approval authority or the experiment's thresholds during scored runs.
