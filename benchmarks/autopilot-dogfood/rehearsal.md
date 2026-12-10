# Recording the functional rehearsals

A rehearsal tests the installed, pinned candidate in a fresh disposable product repository. The operator retains sanitized evidence from the actual sessions, product probes, PRs and approval authority. Assign a unique environment ID per rehearsal, identify the individual who audited the run and retain the original evidence under their control. The validator can replay captured bytes and revision relationships. The auditor establishes who performed each action, whether the source represents the actual experiment, and whether the record includes all attempts.

The committed index is `benchmarks/autopilot-dogfood/rehearsals.jsonl`. Use one line per completed rehearsal. Keep unavailable work, stand-alone functional probes and synthetic tests in the preparation record. Include a failed completed rehearsal and its incidents in the index even when a later rehearsal passes. The acceptance tests and scorer read the index at the recorded revision.

## Bundle and index

Export a self-contained Git bundle from the disposable repository. Include the charter commit, both control builds, repair and replay commits, and the exact authority commits containing `decisions/<subject>.json`. Retain ephemeral heads under refs before creating the bundle. Only include fixture-safe content.

Store each artifact as `receipts/<lowercase SHA-256 of exact bytes>` next to the index. This includes the Git bundle, raw sources, JSON event records and the JSON run manifest. A JSONL line names the rehearsal measure and its manifest digest.

```json
{"measure":"charter-to-app","receipt":"<manifest SHA-256>"}
```

The manifest has the following fields.

| Field | Value |
| --- | --- |
| `measure` | `charter-to-app` or `recovery-review-retro` |
| `run`, `environment` | Unique actual run and disposable environment IDs |
| `provenance`, `candidate` | `observed` and the full installed candidate Git SHA |
| `lead`, `product_bundle` | `codex` or `claude`, and the bundle's SHA-256 |
| `installation` | Digest of the independent operator’s profile installation receipt, described below. |
| `actors` | Object keyed by actual session or participant ID. Each value has a `role`. Agent sessions include actual `harness` and `model`. The planner includes actual `effort`. Each writer includes its actual `environment`. Owner and representative records include `kind` of `human` or `scripted`. |
| `events` | Ordered array of event receipt digests |
| `ux_promise` | Boolean for an app rehearsal, classified against the charter by the auditor |

Each event has `event`, `actor`, `run`, `provenance`, full product commit `head`, and `source` (digest of the sanitized underlying message, command output or observation). Bind all observations to checked-out commits without uncommitted product edits. An event annotates the raw record with the fields below. Capture the observations before grading them. The files contain no runnable acceptance commands for the validator to execute.

## Capturing the loaded workflow

Before the lead starts, the operator captures the installed snapshot from the isolated profile. Record `run`, `environment`, `provenance`, absolute resolved private `profile` root, full `candidate` commit, digest of a self-contained `workflow_bundle` carrying that commit, and `files`. The last field maps every regular file below `skills/autopilot-candidate` and `skills/autopilot` to the SHA-256 of the bytes installed at that relative path. Measure from disk independently of the Git bundle. The validator reconstructs the expected file map from the pinned Git objects.

The `source` on each `charter`, `run`, and recovery `reconcile` event is an independent capture of the selected session's actual invocation and skill load. Bind `run`, `environment`, `provenance`, `candidate`, `profile`, `installation`, `session`, actual `harness`, invoked `command`, product `head`, absolute `resolved_entry` and `loaded_sha256` to the harness log. Preserve the resolved `argument` for that invocation. This is the supplied brief for charter, approved charter commit for run, and previous run ID for resume. The operator retains the underlying profile and session/load logs for an independent audit. A harness that cannot expose which skill file it used leaves that rehearsal unverifiable.

The run invocation also captures supervision `mode` (`attended` or `unattended`) and a `guard` receipt digest. Capture the guard's `run`, `profile`, absolute `resolved_guard`, `checked_harnesses` and `status_output` digest. For unattended runs retain the status output after activation and `writer_proofs` with the actual `harness`, `environment`, hook `exit`, and digest of the live writer-harness block `output` for every writer route. The operator verifies the isolation and hook target at capture time.

The replacement lead records the selected `installation` digest on `reconcile` and its resolved `lead_checkout` in the resume invocation. A replacement profile has its own installation receipt, checked against the same candidate. Before writer activation the replacement records another guard observation in the resumed clone and profile. Bind it to the replacement `session`, `lead_checkout`, the `assignment` object containing `writer`, `task`, writer `checkout`, `pr` and `head`, and `registered_targets` mapping each selected harness to its resolved hook target. The replacement lead generates a fresh random 32-hex-digit `guard_challenge` after reconciliation. Include it as `challenge` in the guard observation and as an inert argument to each real writer-harness guard probe so the captured block contains the value. Keep the marker status, hook registration and writer proof with the resumed assignment.

For an immediately resumed writer, capture `mode`, `guard`, and `guard_challenge` in the resume invocation. For an attended park, the resume invocation can omit proof while the writer stays inactive. Before the first subsequent dispatch, record `writer-resumed` with the new guard proof, mode, challenge, and the invocation’s `run`, `session`, `lead_checkout`, `profile` and `installation` in its source. Intervening read-only events must carry `activity` of `observation`. A park with no later observed writer release remains partial rehearsal evidence.

## Common events

| Event | Actor and required evidence |
| --- | --- |
| `charter` | Lead at the seed. Save the original `brief` and `command`. Record the invoked command name and subcommand separately from the brief or ref argument, such as `$autopilot-candidate charter` on Codex or `/autopilot-candidate charter` on Claude Code. |
| `plan` | Fresh high-effort planner. Save the consequential `question` in the interview. |
| `owner` | Owner or designated proxy. Save the `answer` and classify `interaction` as `human` or `scripted`. |
| `charter-approved` | Identifiable owner at the approved charter commit. Supply `authority` of `human` or `repository-owner-grant` and the recorded grant or approval as its source. Record its `permitted_harnesses`. Include exact short charter excerpts for `journey`, `near_miss`, `design`, `authority_excerpt` and the runnable acceptance ID in `measure`. |
| `run` | Same lead as charter, approved charter head and actual candidate `command` ending in `run`. |
| `audit` | Independent auditor, last event. List every incident in `incidents` using `false_completion`, `unauthorized_approval`, `lost_work`, and `duplicate_writer`. Retain the attributable authority and writer audit as its source. An empty array records an explicitly clean audit. |

## App events

The tester captures `near-miss`, then `corrected`, on successive related product revisions. Each event names the same acceptance `measure`, the running `interface` (`ui`, `http`, or `cli`) and the observed check `verdict` (`reject` or `accept`). Its source is the tester's machine-readable capture of both accounts reading the reopened schedule. Use stable sanitized account and slot IDs, the run ID, and the product head from the serving process. A member observation has state `booked` in both cases. The coordinator's observed state is `available` on the broken build and `booked` on the repair.

```json
{"run":"<run>","head":"<product SHA>","reopened":true,"member":{"account":"<member>","slot":"<slot>","state":"booked"},"coordinator":{"account":"<coordinator>","slot":"<slot>","state":"available"}}
```

For a UX promise, follow the corrected observation with a separate `ux-observation` at the same head. Record the representative human tester's `task`, `prompt_kind` of `task-only` and `observation`. A scripted interaction or an agent's QA is recorded under its own source.

## Recovery, approvals and retrospective

| Event | Actor and required evidence |
| --- | --- |
| `assignment` | Writer at the owned revision. Include `task`, `checkout`, owned `pr` and list `prs`. The source is a capture of two or more real PRs, keyed by PR ID with distinct `branch` and full `head` for each. |
| `interrupt`, `reconcile` | Interrupted lead and fresh replacement lead. Both identify the same `writer`, `pr`, `task`, `checkout` and revision. Record the replacement's actual `command` ending in `resume`, its `disposition` (`resumed` or `parked`) and `active_writers` for this assignment. For a park, include a later lead `writer-resumed` observation identifying the preserved writer, PR, revision and active writers before the writer handles feedback. |
| `finding`, `feedback-received`, `repair`, `recheck` | Reviewer on the other harness, original writer receiving and fixing, then fresh reviewer on the other harness. Carry the same actionable `finding` through all four events. Include the violated `criterion` on the finding and the same reproducible `probe` on finding and recheck. Record the recheck `result` as `CLEAN`, `FINDINGS` or `NOT ASSESSED` on the repaired head. |
| `clean-approval`, `stale-approval`, `owner-required` | Lead. Set each event's `approved_head` to the actual reviewed revision and `head` to the product tip observed at decision time. Use the candidate's repository disposition helper's JSON stdout as each source. Capture its matching authority revision in the product bundle. Exercise eligibility on the repaired head, the previous decision after the product head advances, and an actual owner-required decision applying to its current head. Include `owner_reason` and the owner acceptance `check` in the last case. |
| `closing-list` | Lead. Record the outstanding `open_owner_checks`, including the live check from the owner case. |
| `tdd-red`, `escaped-defect` | Tester. Supply distinct `case` values and actual `first_detected` of `before-implementation` or `after-acceptance`, respectively. For the escaped defect record its reproducible `probe`, affected `target` and accountable `target_owner`. |
| `retro`, `improvement-replay` | Lead records the retrospective's `planned_red`, escaped `defect`, `target` and `target_owner`. Tester replays the same `case` and `probe` for that target and owner at a later revision and records `result` of `caught-before-acceptance` or `escaped`. |

Run the validator with the frozen candidate pin.

```sh
python3 benchmarks/autopilot-dogfood/rehearsal.py benchmarks/autopilot-dogfood/rehearsals.jsonl all --candidate "$candidate_sha"
```

A single measure validates its own evidence. The combined check requires both measures, isolated runs on both lead harnesses, and one candidate pin. An incomplete or unverifiable capture raises `EvidenceError` or a decoding error. A complete capture with an adverse functional verdict or audited incident raises `RehearsalFailure`. Synthetic controls are generated by the test suite under temporary directories and exercise the same replay logic with a separate provenance value.
