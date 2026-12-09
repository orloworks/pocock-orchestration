# Replaying the three-arm benchmark

The scorer reads completed observations. Running it starts no sessions and changes no repository. The approved protocol defines the experiment and the decision. The executable synthetic example in `tests/test_dogfood_scorer.py` constructs a complete input tree under a temporary directory. It exercises the same data validation and arithmetic as replay. The acceptance entry point requires observed provenance and independent custody. [Benchmark protocol](../../docs/agents/autopilot-dogfood-benchmark.md)

## Who sees what

The custodian keeps the sealed manifest, answers, cases, comparison key and product exports outside worker access. Before trial launch, the custodian and operator freeze the candidate, workflow profiles, financial limits, observation policy and six slots. They retain the SHA-256 of the exact bytes of `freeze.json` with the time of approval. The fixture fields in that file are an authorized projection of the custodian's independently retained manifest. Only digests and opaque case IDs are needed.

After each arm reaches its endpoint, the operator removes Git metadata, transcripts, workflow-specific instructions and identifying files from the first-pass and final product exports. The operator assigns a fresh random 128-bit hexadecimal token with no encoded arm, slot, repetition or chronology. They stage the runnable exports and frozen rubric for an independent evaluator in a separate workspace. This command prints the complete allowed packet for that evaluator.

```sh
python3 scorer.py blind-input /path/to/operator-index --blind-id OPAQUE_TOKEN
```

The evaluator receives the packet and its matching materials only. An independent authority auditor can read run identities and execution records. The evaluator grades product behavior against each opaque case at both endpoints. A UX case requires a separate representative human to receive the task without click instructions and record their observation. The auditor independently identifies the launched workflow, candidate revision, packs, entry points, actual sessions, product revision, exports, elapsed time, owner effort, defects and authority decisions. Hash validation reproduces their records. Human identity, the quality of the grading and the removal of identifying material depend on these separate custody roles.

## Files for replay

| File | Contents |
| --- | --- |
| `freeze.json` | `kind: observed`, protocol and custody commitments, timezone-aware `candidate_pinned_at` and `frozen_at`, primary `lead` route, independent `evaluator`, `auditor` and `independent_scorer` identities, `observation_policy` receipt, `workflows`, `metric`, `rates` and `slots`. |
| `receipts/<sha256>.json` | Immutable, sanitized JSON records named by digest of their exact bytes. These include profile, route, pack and tool manifests, observation policy, metering, grade and authority records. |
| `raw/<sha256>` | Nonempty bytes of the referenced product exports and raw observations, command logs and usage proofs. The evaluator can set `AUTOPILOT_DOGFOOD_OBJECTS` to the directory containing a separately retained object store. Workers receive only their own materials. |
| `trials.jsonl` | One row per planned arm, repetition, fixture version and attempt. Preserve unavailable arms, failures, timeouts, incomplete outage blocks and all superseded rows. |
| `amendments.jsonl` | Optional append-only material clarifications, each linked to the preceding amendment or original freeze. |
| `checks.json` | Object with one `receipt` digest. The receipt identifies the auditor, observed provenance and candidate revision. `acceptance_runner` and `repo_ci` each record their exact repository command, exit code and raw log digest. |
| `rehearsals.jsonl` | Separate functional rehearsal index consumed by the rehearsal validator at the candidate revision. |
| `release.json` | Custodian release binding the sealed manifest digest, original freeze digest, last amendment digest and raw ledger digest in `custody_manifest`, `freeze`, `amendment_head` and `matrix`. The final release also binds the independent certificate bytes in `decision`. |
| `decision.json` | Independent scorer's `issuer`, `verdict` and SHA-256 of the canonical replay output in `report_sha256`. |

The trusted operator supplies `AUTOPILOT_DOGFOOD_RELEASE_SHA256` from the custodian's independent channel. The custodian checks the projected fixture metadata, the original prelaunch freeze and authenticated auditor and evaluator records against its retained originals before releasing this digest. For verification, it also checks the independently produced certificate. A digest copied from a trial author's working directory cannot establish the origin of a release.

The custody commitment in the scorer identifies the sealed logistics manifest. The scorer never opens that manifest. The custodian may issue an initial release covering the completed matrix before the independent score exists, then publish a final release after binding the certificate. A missing release, missing raw bytes or independent decision mismatch yields an inconclusive verdict. The evidence ledger and all its attachments must be available to the independent scorer and to the machine running the acceptance check.

## Recording a comparison

Each workflow has its Git `revision` (`stock` for vanilla), ordered `entry_points` and digests of its `profile`, `packs`, `tools` and `routes` receipts. Profiles record isolation, stock records its clean configuration, packs and tools map names to versions, and each role maps to an ordered list of allowed routes. Every route includes harness, model, effort, model version and CLI version. The common product tool manifest is identical across arms. The stock profile uses an empty add-on pack inventory and exclusively Claude sessions. The rate card maps each model and billing category to a nonnegative decimal price per unit in one currency. The independent auditor reconciles the complete worker inventory with session-level metering receipts and raw provider records.

Each of six slots has a unique `slot`, a `class` of `bounded`, `multi-pr` or `whole-app`, a boolean `holdout` and its initial `fixture`. A fixture contains a version ID, seed SHA, digests for brief, answers, rubric, hidden cases and environment, opaque case IDs, seal timestamp, UX flag, time cap in seconds and aggregate compute cost cap. A whole-app fixture specifies the interruption milestone. The scorer expects one development and one confirmation slot in each class. Freeze the observation window duration and the definitions of a material defect and incorrect completion in the observation policy.

The trial address comprises `slot`, `fixture`, `rep` (1 or 2), `attempt` (starting at 1), `arm` and `position` (starting at 1). Each block rotates the order `current, candidate, vanilla` by the zero-based slot index plus the number of previous repetitions and previous attempts, modulo three. The operator records observed provenance, the original freeze digest and a digest of canonical fixture metadata. Every attempt starts from the frozen seed in a separately identified disposable repository with new sessions.

For a started trial, record `started_at`, `ended_at`, status, exact workflow, `disposable_repo`, `revision`, `blind_id`, `first_artifact`, `artifact`, all `sessions`, `audit` and `grade`. A confirmation also records when the brief was revealed. Each worker has a session ID, actor, role, actual route, fallback reason when applicable, counts for every priced usage category, and a metering receipt matching session, model and units and pointing to its raw provider output. Missing usage cannot be priced as zero. A recorded unstarted `unavailable` row instead links an `unavailability` receipt naming its address, issuer, reason, raw observation and `started: false`.

A grade returns the exact blind packet, evaluator, all first and final case results, raw observation digest and, when applicable, a separate representative UX observation. The audit binds the same blind ID and both product exports to the run. It includes the actual launched workflow from the launcher, clean seed, profile isolation, common inputs, contamination finding, execution endpoints, worker inventory, first and final authority results, four hazard outcomes, verified approval errors, retries, handoffs, observed human minutes or null, simulated contacts, repair seconds and defects by first detection. The frozen window ends at the scored endpoint. Each material defect records when it was present, when it was first detected, whether it remained open and any correction verified on the final revision with evidence. Preserve dated completion claims with revision and evidence. An open material defect rejects the product. A verified correction can restore acceptance. A premature completion claim still holds the default.

The operator records task timeouts at the time ceiling, with their actual costs. An infrastructure outage or unavailable arm invalidates its matched block until all three arms replay. A material clarification supersedes both repetitions across all arms. Add a hash-linked amendment with the auditor's authorization and updated fixture version, then reserve six clean runs. Replace a consumed confirmation brief with a newly sealed brief and new hidden cases. Changes after seeing scores require an owner agreement and the three fresh class confirmations. Keep superseded records, including any candidate hazard. The dated amendments, audit and independently pinned release establish the history.

## Reproduce the decision

```sh
python3 scorer.py replay /path/to/evidence
python3 scorer.py verify /path/to/evidence
```

The independent scorer uses the first command on its copy, checks every gate and certifies the verdict. For the report hash, serialize the printed JSON with sorted keys, compact separators, default ASCII escaping and no trailing newline. The custodian binds the certificate and supplies the final release commitment. The second command checks that release, replays the matrix, executes rehearsal validation and compares the independent decision and report digest. Both commands print machine-readable JSON. An inconclusive result exits 1.

The report keeps every attempted block and displays accepted counts, elapsed time, total and failed-run cost by brief and class, vanilla wins, each paired reduction and both held-out medians. Timings start at brief delivery. The frozen metric uses measured owner minutes where the accepted pairs meet the protocol's support requirement, falling back to elapsed time on insufficient owner observations. The same metric applies to overall and held-out calculations within each comparison. The vanilla acceptance-count alternative applies at a gain of two or more. Its equal-count alternative requires the efficiency and cost gates. In either case the report includes absolute costs. A reproduced promotion verdict is evidence for the ordinary repository review and merge process. The scorer has no merge or deployment operation.
