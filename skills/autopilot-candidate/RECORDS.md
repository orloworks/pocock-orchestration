# Candidate run records

## Isolated entry points

The operator creates a fresh product repository and session for each attempt, with a private snapshot of the candidate and its sibling workflow. From the workflow source, replace the variables below with the selected immutable candidate SHA and an empty directory outside the product checkout. Record that SHA before the run.

```sh
git archive "$candidate_sha" skills/autopilot-candidate skills/autopilot | tar -x -C "$profile"
```

Load the candidate from that snapshot in the selected lead's private skill scope, keeping the two skill directories adjacent. A file-based harness can read `$profile/skills/autopilot-candidate/SKILL.md` directly and execute its named command. Mount the pinned specialist packs separately in the isolated session. Record the pack versions, resolved route table, harness versions, actual sessions and machine identity in the run parent. Resolve guard, acceptance and result-check paths relative to the snapshot, including paths supplied in child briefs. Have the operator verify the writer guard's actual hook target in the isolated environment. The live skill symlink and machine routes stay with the installed workflow. Scored arms use their own profiles and budgets under the approved benchmark protocol.

## Handoff and resume

Use the product's tracker parent as the durable ledger. Persist the run ID, immutable workflow and charter revisions, target repo/base, remaining budget, acceptance IDs, open owner checks and decision links. Each assignment entry records its stable request ID, ticket or PR, writer, role, actual route, attempt, environment, task/thread, checkout path, branch, base and last verified SHA. Save the request ID before issuing a dispatch. Attach returned IDs, observed SHAs, evidence links and cleanup state when known. A missing result leaves an outstanding assignment.

Reconcile the previous lead's status first. A live lead retains supervision. For each writer, match the request ID and route to runtime activity, then compare the recorded checkout, branch, HEAD and pending edits with Git. If active and identified, resume supervising that assignment. If finished, validate the existing result against the assignment with the pinned sibling's `bin/check-result` and preserve the candidate. If confirmed stopped, reconcile and retain partial edits before a replacement inherits the evidence. If identity, termination or checkout ownership is uncertain, park the ticket with the exact discrepancy. Keep the checkout, refs and guard while any writer remains unconfirmed. Independent units can continue once the replacement lead has completed the resume command’s guard checks in its own clone and profile. Record the new marker and actual writer-harness block with the resumed assignment.

## Repository decisions

Use the repository's protected review and merge policy. In a disposable fixture with a Git-backed approval publisher, only the repository authority may update the protected origin branch `autopilot-decisions`. Product writers have access only to their product branches. The publisher writes `decisions/<subject>.json` for each PR or equivalent work unit, using the actual repository check or decision as its source. The subject is a stable slug; bind it to the PR and product branch on the tracker before review.

```json
{
  "subject": "pr-1",
  "head_ref": "refs/remotes/origin/work",
  "head": "<full product commit ID>",
  "decision": "clear",
  "source": "<repository approval, check or owner-decision record>"
}
```

From a clean lead-owned clone of the operator-verified origin, fetch the product and decision branches, then run `bin/disposition pr-1 refs/remotes/origin/work` from the pinned candidate skill. The helper compares both local tips to the published tips in one origin listing and reads the decision blob from the resulting authority commit. Save its output and exit status. `clear` for the matching head yields `eligible` (0). A different head yields `stale`; a current `owner-required` or `hold` keeps the corresponding disposition (1). Missing, inconsistent or malformed inputs need investigation (2). An eligible record still goes through the normal PR gate and head-matched merge. The helper is read-only. Branch protection, source authentication and who may publish decisions are enforced by the repository host. An offline replay supplies synthetic control evidence only when a test authored its own decisions.
