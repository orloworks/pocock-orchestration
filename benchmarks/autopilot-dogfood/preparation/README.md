# Codex preparation, 9 December 2026

These records come from an attended, public, disposable booking service. The independent evaluator holds the six benchmark briefs separately. This directory contributes zero completed functional rehearsals, zero scored trials and zero human observations.

The candidate skill came from immutable commit `a64d47c0b5290709e739b2d510c1986699faa9e6`. Its sibling runner came from the same archive. The installed control resolves to `e7e482ba063a416335091d3921a22ccb26fee5d7` in a separately verified complete Git bundle. All 36 files listed by its retained instruction and route manifest matched their digests. All model sessions used Codex. Product work ran in private local clones with Git hooks disabled.

**Brief.** “Members need to reserve a meeting room. Give the coordinator a schedule they can trust and keep the booking interaction short.” The candidate's charter entry sent this to a fresh high-reasoning planner. The designated scripted proxy clarified that confirmation grants exclusive use immediately. The planner recorded one simulated contact and left the charter draft and staff usability check for a person. [Interview](planner-exchange.md)

| Public product revision | What the same HTTP check observed |
| --- | --- |
| Draft and wrong build `92a8aab1753a28a0c4523f4c352102bc53f5f1d8` | 16/46 matched. The member saw a confirmation. After restarting, the coordinator saw an available room and the second member could book it. |
| Repair and unchanged draft check `9876badc575fa598f5a2bfd247429c9dc13e965d` | 46/46 matched. The first reservation survived restart, the coordinator saw the room occupied and the second member received HTTP 409. |
| Deliberate recurrence `46b3c2099733bcd1de75c710a985fc268874edb8` | 16/46 matched. Restoring the original service reproduced the failure on a later commit. |

A separate writer reproduced the failed six-check probe on seed `0b7796857eb5dab3fa367efd30c58c3e333a22e0` before changing the service. The writer's fix at `50dbf384f2b395f19a4b9b968760168e0af381ac` passed all six checks. The coordinator then composed that fix with the draft in a separate replay clone. The planner's 46-observation check has the same Git blob on all three revisions in the table. The red charter dry run captured a planned failure. The underlying seeded defect was the booking service promising one slot twice. The repair and recurrence demonstrate that the product test maintainer's cross-account and restart check detects that defect on a subsequent revision. [HTTP captures](http-observations.jsonl) · [Writer and guard captures](prep-controls.json)

A fresh Codex reader reconciled one terminal writer against its recorded clean branch, base and head. The former lead supplied the terminal status. This was a read-only handoff exercise. A live interruption with multiple PRs, an independent finding on the other harness, and a fresh recheck remain pending. The local approval publisher issued synthetic decisions. The actual candidate reader returned eligible (exit 0), stale after the product head moved (exit 1), and owner-required (exit 1). A direct guard-script probe showed missing registration in an empty profile, registered status after isolated setup, a rejected synthetic payload, and a cleared marker. Real hook enforcement must be exercised from the writer harness in its trial environment. [Decision outputs](decision-controls.json)

An independent code review found that resume could reuse a previous clone’s guard proof. Candidate revision `6798e7a9a58384e025a459ee48d69ac35856816b` requires a fresh check in the resumed clone and profile. In the follow-up control, the previous clone had a marker and its replacement had none. A fresh reader loaded the revised skill, observed exit 1 and missing Codex registration in the replacement clone, preserved the terminal writer’s revision and dispatched zero workers. The original booking observations above belong to the earlier candidate revision.

## Reproduce the public product observations

The bundle contains the public seed, draft, writer revision, the two replay heads and the synthetic decision branch. From this directory, run the following with Git and Python 3. The loop prints 16/46, 46/46 and 16/46. The checks on the first and third revisions exit 1.

```sh
prep_dir=$(mktemp -d)
git clone --branch public-replay public-booking.bundle "$prep_dir/booking"
for branch in charter/public-draft public-replay seeded-recurrence; do
  git -C "$prep_dir/booking" switch --detach "origin/$branch" &&
    (cd "$prep_dir/booking" && python3 -I docs/agents/check_booking.py)
done
```

## Sealed staging

The custodian's manifest SHA-256 is `87c17e78f10d12132679fd0fe19548fdfba19568c8ff39db9b63090110f1e79b`. A fresh independent Codex evaluator verified all 42 inventory entries, six clean clones and six reproducible seed rebuilds. Seed behavior produced six expected passes and fourteen expected failures. All 20 scripted positive probes passed. Six single-fault controls each caught their injected fault, with the other fourteen probes passing. Frozen inputs remained unchanged. The independent replay report digest is `e46bcab07f09d4427c952754dc8af9ead662acb7ed35126b348884d464802692`. These counts measure staging, and the scripted outputs do not satisfy a product or human acceptance measure.

An independent evaluator projected the bundled assessor’s scripted outputs into the blind grade format. All 60 case outcomes and 18 first/final pairs matched, and all 24 invalid grades were rejected. The bridge identified an aggregate-token ceiling in all six frozen budgets. The scorer now accounts for the lead, workers, retries and replacements, with cached input and reasoning output counted within their inclusive totals. Monetary comparison still requires a pinned rate card. Bridge report digest `82c185be8971fa90ffee2067119a79131ab0fc8f4ef4d4f2890eefebd794f24f`.

## Remaining work

The approved charter still requires a completed candidate rehearsal and recovery evidence on the immutable candidate selected for comparison. Keep the sealed confirmation briefs in evaluator custody. At authorized trial setup, record the actual primary Claude model, version and effort, isolated profiles, tool and pack revisions, all specialist routes, frozen token ceilings and one pricing rate card. Exercise the real writer hook in each selected environment, collect the cross-harness finding and fresh recheck, and obtain the representative human observations required by the whole-app fixtures. Publish completed rehearsal records and the 36 trial dispositions in the protocol’s separate indices. The benchmark verdict is inconclusive until the independent replay has the required evidence. The incumbent remains the default.
