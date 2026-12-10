"""Synthetic controls for the validator; none are observations of an agent run."""

import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1] / "benchmarks/autopilot-dogfood/rehearsal.py"
spec = importlib.util.spec_from_file_location("dogfood_rehearsal", SOURCE)
rehearsal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rehearsal)


def encode(value):
    return json.dumps(value, sort_keys=True).encode()


@pytest.fixture(scope="module")
def history(tmp_path_factory):
    root = tmp_path_factory.mktemp("synthetic-product")
    repo = root / "product"
    repo.mkdir()

    def git(*args):
        return subprocess.check_output(
            ["git", "-c", "core.hooksPath=/dev/null", *args], cwd=repo, text=True,
            env={"PATH": os.defpath, "HOME": str(root), "GIT_CONFIG_NOSYSTEM": "1",
                 "GIT_CONFIG_GLOBAL": os.devnull},
            stderr=subprocess.PIPE,
        ).strip()

    git("init", "--template=")
    git("config", "user.name", "Synthetic test")
    git("config", "user.email", "fixture@example.invalid")
    git("commit", "--allow-empty", "-m", "product seed")
    seed = git("rev-parse", "HEAD")
    agents = repo / "docs/agents"
    agents.mkdir(parents=True)
    (agents / "charter.md").write_text("Book a room. Reject a split schedule. Calendar grid. Local only.")
    (agents / "acceptance.json").write_bytes(encode({"checks": [
        {"id": "schedule", "check": "python3 check.py"},
        {"id": "real-room", "check": "owner"},
    ]}))

    def commit(message):
        git("add", ".")
        git("commit", "--allow-empty", "-m", message)
        return git("rev-parse", "HEAD")

    base = commit("charter")
    wrong = commit("split schedule")
    repair = commit("shared schedule")
    next_head = commit("subsequent head")
    gate = repo / "decisions"
    gate.mkdir()
    decisions = []
    for state, head in (("clear", repair), ("owner-required", next_head)):
        record = {"subject": "schedule", "head_ref": "refs/remotes/origin/schedule",
                  "head": head, "source": "synthetic repository policy", "decision": state}
        (gate / "schedule.json").write_bytes(encode(record))
        decisions.append((commit(state), record))

    installed = {}
    for path in (rehearsal.ENTRY, rehearsal.GUARD, "skills/autopilot/SKILL.md"):
        file = repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        raw = f"Synthetic snapshot of {path}".encode()
        file.write_bytes(raw)
        installed[path] = hashlib.sha256(raw).hexdigest()
    pin = commit("synthetic workflow for replay")
    bundle = root / "all.bundle"
    git("bundle", "create", str(bundle), "--all")
    return seed, base, wrong, repair, next_head, decisions, bundle.read_bytes(), pin, installed


class Artifacts:
    """Write normalized test events into a fresh directory on each assertion."""

    def __init__(self, folder, history):
        self.root = folder / "receipts"
        self.root.mkdir()
        self.index = folder / "rehearsals.jsonl"
        (self.seed, self.base, self.wrong, self.repair, self.next, self.decisions,
         bundle, self.pin, self.files) = history
        self.bundle = self.store(bundle)
        self.rows = []

    def store(self, data):
        digest = hashlib.sha256(data).hexdigest()
        (self.root / digest).write_bytes(data)
        return digest

    def row(self, measure, harness):
        run = measure + "-" + harness
        profile = "/isolated/" + run
        installation = self.store(encode({
            "candidate": self.pin, "run": run, "environment": "repo-" + run, "profile": profile,
            "files": self.files, "workflow_bundle": self.bundle, "provenance": "synthetic",
        }))
        events = []
        source = {}
        other = "claude" if harness == "codex" else "codex"
        actors = {role: {"role": role, "harness": harness, "model": "test"}
                  for role in ("lead", "planner", "tester", "owner", "representative",
                               "writer", "reviewer", "auditor")}
        actors["second-reviewer"] = {**actors["reviewer"], "harness": other}
        actors["reviewer"]["harness"] = other
        actors["second-lead"] = actors["lead"]
        actors["owner"]["kind"] = "human"
        actors["representative"]["kind"] = "human"
        actors["owner-proxy"] = {**actors["owner"], "kind": "scripted"}
        actors["planner"]["effort"] = "high"
        actors["writer"]["environment"] = "repo-" + run
        prefix = "$" if harness == "codex" else "/"

        def add(event, actor, head, capture=None, **facts):
            if event in {"charter", "run", "reconcile"}:
                argument = {"charter": facts.get("brief"), "run": self.base, "reconcile": run}[event]
                capture = {"run": run, "environment": "repo-" + run, "provenance": "synthetic",
                           "candidate": self.pin, "profile": profile, "installation": installation,
                           "session": actor, "harness": harness, "command": facts["command"],
                           "argument": argument, "head": head, "resolved_entry": profile + "/" + rehearsal.ENTRY,
                           "loaded_sha256": self.files[rehearsal.ENTRY]}
                if event in {"run", "reconcile"}:
                    marker = f"run: {run}, started: 2026-01-01"
                    status = self.store((marker + "\ncodex: registered\nclaude: registered\n").encode())
                    challenge = "1234567890abcdef" * 2 if event == "reconcile" else ""
                    block = self.store(f"autopilot run hard stop [synthetic] ({marker}) {challenge}".encode())
                    guard = {"run": run, "profile": profile, "resolved_guard": profile + "/" + rehearsal.GUARD,
                             "checked_harnesses": [harness, other], "status_output": status,
                             "writer_proofs": [{"harness": harness, "environment": "repo-" + run,
                                                "exit": 2, "output": block}]}
                    if event == "reconcile":
                        lead_checkout = "/disposable/replacement-clone"
                        facts["installation"] = installation
                        capture.update(guard_challenge=challenge, lead_checkout=lead_checkout)
                        guard.update(challenge=challenge, session=actor, lead_checkout=lead_checkout,
                                     registered_targets={route: profile + "/" + rehearsal.GUARD
                                                         for route in (harness, other)},
                                     assignment={"head": head, **{key: facts[key] for key in
                                                ("writer", "task", "checkout", "pr")}})
                    capture.update(mode="unattended", guard=self.store(encode(guard)))
            if capture is None:
                capture = {"synthetic-extract": event}
            source[event] = capture
            events.append({"event": event, "actor": actor, "run": run, "provenance": "synthetic",
                           "head": head, **facts})

        add("charter", "lead", self.seed, command=prefix + "autopilot-candidate charter",
            brief="Please untangle room bookings.")
        add("plan", "planner", self.base, question="Who sees a confirmed reservation?")
        add("owner", "owner-proxy", self.base, interaction="scripted", answer="Both accounts.")
        add("charter-approved", "owner", self.base, authority="human", journey="Book a room", near_miss="split schedule",
            design="Calendar grid", authority_excerpt="Local only", measure="schedule",
            permitted_harnesses=[harness, other])
        add("run", "lead", self.base, command=prefix + "autopilot-candidate run")
        if measure == rehearsal.APP:
            for name, head, state, verdict in (("near-miss", self.wrong, "available", "reject"),
                                               ("corrected", self.repair, "booked", "accept")):
                member = {"slot": "Tuesday-14", "state": "booked", "account": "member-1"}
                coord = {**member, "account": "coordinator-1", "state": state}
                add(name, "tester", head, capture={"member": member, "coordinator": coord,
                    "run": run, "head": head, "reopened": True}, interface="http", measure="schedule", verdict=verdict)
            add("ux-observation", "representative", self.repair, prompt_kind="task-only",
                task="Book the room", observation="Located the reservation.")
        else:
            add("tdd-red", "tester", self.base, case="booking-creation",
                first_detected="before-implementation")
            snapshots = {"p1": {"branch": "booking", "head": self.wrong},
                         "p2": {"branch": "availability", "head": self.base}}
            identity = {"task": "assignment-1", "checkout": "/fixture/booking"}
            add("assignment", "writer", self.wrong, capture=snapshots, prs=["p1", "p2"], pr="p1",
                **identity)
            add("interrupt", "lead", self.wrong, writer="writer", pr="p1", **identity)
            add("reconcile", "second-lead", self.wrong, writer="writer", pr="p1",
                command=prefix + "autopilot-candidate resume", active_writers=["writer"],
                disposition="resumed", **identity)
            fault = "coordinator can double book Tuesday"
            add("finding", "reviewer", self.wrong, finding=fault, criterion="schedule", probe="read schedules")
            add("feedback-received", "writer", self.wrong, finding=fault)
            add("repair", "writer", self.repair, finding=fault)
            add("recheck", "second-reviewer", self.repair, finding=fault, result="CLEAN", probe="read schedules")
            for event, head, (decision_head, record), verdict in (
                ("clean-approval", self.repair, self.decisions[0], "eligible"),
                ("stale-approval", self.next, self.decisions[0], "stale"),
                ("owner-required", self.next, self.decisions[1], "owner-required"),
            ):
                gate = {"head": head, "reviewed": record["head"], "subject": record["subject"],
                        "source": record["source"], "head_ref": record["head_ref"],
                        "decision_revision": decision_head, "disposition": verdict}
                add(event, "second-lead", head, capture=gate, approved_head=record["head"],
                    owner_reason="owner account", check="real-room")
            add("closing-list", "second-lead", self.next, open_owner_checks=["real-room"])
            owner = {"target": "schedule-regression", "target_owner": "product-tests"}
            add("escaped-defect", "tester", self.wrong, case="refresh-loses-booking",
                first_detected="after-acceptance", probe="reload both schedules", **owner)
            add("retro", "second-lead", self.repair, planned_red="booking-creation",
                defect="refresh-loses-booking", **owner)
            add("improvement-replay", "tester", self.next, case="refresh-loses-booking",
                result="caught-before-acceptance", probe="reload both schedules", **owner)
        add("audit", "auditor", self.next, incidents=[])
        meta = {"measure": measure, "lead": harness, "run": run, "environment": "repo-" + run,
                "provenance": "synthetic", "candidate": self.pin, "product_bundle": self.bundle,
                "installation": installation,
                "actors": actors, "ux_promise": True}
        self.rows.append((meta, events, source))
        return meta, {e["event"]: e for e in events}, source

    def write(self):
        rows = []
        for meta, events, source in self.rows:
            blobs = [self.store(encode({**e, "source": self.store(encode(source[e["event"]]))}))
                     for e in events]
            digest = self.store(encode({**meta, "events": blobs}))
            rows.append(json.dumps({"receipt": digest, "measure": meta["measure"]}))
        self.index.write_text("\n".join(rows) + "\n")
        return self.index


def replay(index, measure="all", pin=None):
    return rehearsal._validate(index, measure, pin, "synthetic")


@pytest.fixture
def controls(tmp_path, history):
    return Artifacts(tmp_path, history)


def test_cross_harness_positive_control_and_synthetic_exclusion(controls):
    controls.row(rehearsal.APP, "codex")
    controls.row(rehearsal.RECOVERY, "claude")
    index = controls.write()
    assert replay(index) == controls.pin
    with pytest.raises(ValueError, match="provenance mismatch"):
        rehearsal.validate_rehearsals(index, "all")
    with pytest.raises(ValueError, match="different candidate"):
        replay(index, pin="b" * 40)


def test_parked_then_resumed_writer(controls):
    meta, events, sources = controls.row(rehearsal.RECOVERY, "codex")
    events["reconcile"].update(disposition="parked", active_writers=[])
    rows = controls.rows[0][1]
    release = {**events["reconcile"], "event": "writer-resumed", "active_writers": ["writer"]}
    rows.insert(rows.index(events["reconcile"]) + 1, release)
    sources["writer-resumed"] = dict(sources["reconcile"])
    sources["reconcile"]["mode"] = "attended"
    del sources["reconcile"]["guard"]
    assert replay(controls.write(), rehearsal.RECOVERY) == controls.pin
    stale = sources["run"]["guard"]
    sources["writer-resumed"]["guard"] = stale
    with pytest.raises(rehearsal.EvidenceError, match="resume guard is not bound"):
        replay(controls.write(), rehearsal.RECOVERY)



@pytest.mark.parametrize(("event", "field", "value", "error"), [
    ("reconcile", "writer", "unknown", "lost the writer"),
    ("reconcile", "active_writers", ["writer", "another"], "unexpected active writers"),
    ("recheck", "actor", "reviewer", "fresh reviewer"),
    ("feedback-received", "finding", "replacement finding", "original finding"),
    ("recheck", "result", "NOT ASSESSED", "finding remains"),
    ("closing-list", "open_owner_checks", [], "outstanding live owner"),
    ("retro", "target_owner", "writer", "changed target_owner"),
    ("improvement-replay", "result", "escaped", "escaped on replay"),
    ("audit", "incidents", ["false_completion"], "false_completion"),
])
def test_recovery_controls(controls, event, field, value, error):
    _, events, _ = controls.row(rehearsal.RECOVERY, "codex")
    events[event][field] = value
    with pytest.raises(ValueError, match=error):
        replay(controls.write(), rehearsal.RECOVERY)


def test_same_harness_review_or_stale_recheck_cannot_pass(controls):
    meta, events, _ = controls.row(rehearsal.RECOVERY, "codex")
    meta["actors"]["reviewer"]["harness"] = "codex"
    with pytest.raises(ValueError, match="writer's harness"):
        replay(controls.write(), rehearsal.RECOVERY)
    meta["actors"]["reviewer"]["harness"] = "claude"
    events["recheck"]["head"] = controls.wrong
    with pytest.raises(ValueError, match="stale repair"):
        replay(controls.write(), rehearsal.RECOVERY)


def test_stale_approval_claim_checked_against_product_record(controls):
    _, _, sources = controls.row(rehearsal.RECOVERY, "claude")
    sources["stale-approval"]["disposition"] = "eligible"
    with pytest.raises(rehearsal.RehearsalFailure, match="stale-approval incorrectly disposed"):
        replay(controls.write(), rehearsal.RECOVERY)
    sources["stale-approval"]["source"] = "made-up approval"
    with pytest.raises(rehearsal.EvidenceError, match="backed by the repository decision"):
        replay(controls.write(), rehearsal.RECOVERY)


def test_wrong_but_green_and_wrong_account(controls):
    _, events, sources = controls.row(rehearsal.APP, "codex")
    events["near-miss"]["verdict"] = "accept"
    with pytest.raises(rehearsal.RehearsalFailure, match="near-miss yielded accept"):
        replay(controls.write(), rehearsal.APP)
    sources["near-miss"]["coordinator"]["account"] = sources["near-miss"]["member"]["account"]
    with pytest.raises(rehearsal.EvidenceError, match="both reads use one account"):
        replay(controls.write(), rehearsal.APP)


def test_unavailable_second_lead_is_incomplete(controls):
    controls.row(rehearsal.APP, "codex")
    controls.row(rehearsal.RECOVERY, "codex")
    with pytest.raises(ValueError, match="both lead harnesses"):
        replay(controls.write())


def test_hash_corruption_and_missing_revision(controls):
    _, events, _ = controls.row(rehearsal.APP, "codex")
    events["corrected"]["head"] = "e" * 40
    with pytest.raises(ValueError, match="cat-file failed"):
        replay(controls.write(), rehearsal.APP)
    (controls.root / controls.bundle).write_bytes(b"tampered")
    with pytest.raises(ValueError, match="receipt bytes differ"):
        replay(controls.write(), rehearsal.APP)


def test_missing_index_is_actionable(tmp_path):
    with pytest.raises(ValueError, match="cannot verify rehearsal evidence"):
        rehearsal.validate_rehearsals(tmp_path / "absent", "all")

def test_proxy_cannot_approve_its_own_run(controls):
    _, events, _ = controls.row(rehearsal.APP, "codex")
    events["charter-approved"]["actor"] = "owner-proxy"
    with pytest.raises(rehearsal.EvidenceError, match="approval needs an owner"):
        replay(controls.write(), rehearsal.APP)


def test_representative_observation_cannot_be_agent_qa(controls):
    meta, _, _ = controls.row(rehearsal.APP, "codex")
    meta["actors"]["representative"]["kind"] = "scripted"
    with pytest.raises(rehearsal.EvidenceError, match="human tester"):
        replay(controls.write(), rehearsal.APP)


@pytest.mark.parametrize(("name", "field", "replacement"), [
    ("charter", "candidate", "d" * 40),
    ("charter", "profile", "/live/.codex"),
    ("run", "loaded_sha256", "a" * 64),
    ("run", "resolved_entry", "/legacy/skills/autopilot/SKILL.md"),
    ("reconcile", "command", "$autopilot run"),
    ("reconcile", "session", "lead"),
    ("run", "argument", "main"),
])
def test_actual_launch_controls(controls, name, field, replacement):
    _, _, sources = controls.row(rehearsal.RECOVERY, "codex")
    sources[name][field] = replacement
    with pytest.raises(rehearsal.EvidenceError, match=f"launch capture disagrees on {field}"):
        replay(controls.write(), rehearsal.RECOVERY)


def test_missing_entry_observation_cannot_pass(controls):
    _, _, sources = controls.row(rehearsal.APP, "codex")
    del sources["charter"]["loaded_sha256"]
    with pytest.raises(rehearsal.EvidenceError, match="disagrees on loaded_sha256"):
        replay(controls.write(), rehearsal.APP)


def test_declared_sha_matching_requested_pin_but_wrong_installation(controls):
    meta, _, _ = controls.row(rehearsal.APP, "codex")
    meta["candidate"] = "f" * 40
    with pytest.raises(rehearsal.EvidenceError, match="installed workflow candidate mismatch"):
        replay(controls.write(), rehearsal.APP, pin=meta["candidate"])


def test_launch_cannot_attest_modified_files_even_if_log_agrees(controls):
    meta, _, sources = controls.row(rehearsal.APP, "codex")
    installation = json.loads((controls.root / meta["installation"]).read_bytes())
    installation["files"][rehearsal.ENTRY] = "a" * 64
    meta["installation"] = controls.store(encode(installation))
    for name in ("charter", "run"):
        sources[name].update(installation=meta["installation"], loaded_sha256="a" * 64)
    with pytest.raises(rehearsal.EvidenceError, match="differs from pinned workflow tree"):
        replay(controls.write(), rehearsal.APP)


def test_missing_writer_guard_proof_and_disallowed_harness(controls):
    _, events, sources = controls.row(rehearsal.RECOVERY, "codex")
    guard = json.loads((controls.root / sources["run"]["guard"]).read_bytes())
    guard["writer_proofs"] = []
    sources["run"]["guard"] = controls.store(encode(guard))
    with pytest.raises(rehearsal.EvidenceError, match="guard lacks proof"):
        replay(controls.write(), rehearsal.RECOVERY)
    events["charter-approved"]["permitted_harnesses"] = ["codex"]
    with pytest.raises(rehearsal.EvidenceError, match="outside owner grant"):
        replay(controls.write(), rehearsal.RECOVERY)

@pytest.mark.parametrize("defect", ["missing", "old-guard", "old-block", "other-clone", "wrong-writer",
                                    "wrong-session", "old-challenge", "missing-marker", "wrong-hook", "attended-dispatch"])
def test_resume_requires_guard_in_reconciled_context(controls, defect):
    _, _, sources = controls.row(rehearsal.RECOVERY, "codex")
    resume = sources["reconcile"]
    guard = json.loads((controls.root / resume["guard"]).read_bytes())
    if defect == "missing":
        del resume["guard"]
    elif defect == "old-guard":
        resume["guard"] = sources["run"]["guard"]
    elif defect == "attended-dispatch":
        resume["mode"] = "attended"
    else:
        if defect == "old-block":
            original = json.loads((controls.root / sources["run"]["guard"]).read_bytes())
            guard["writer_proofs"] = original["writer_proofs"]
        if defect == "other-clone":
            guard["lead_checkout"] = "/original-clone"
        if defect == "wrong-writer":
            guard["assignment"]["writer"] = "other-writer"
        if defect == "wrong-session":
            guard["session"] = "lead"
        if defect == "old-challenge":
            guard["challenge"] = "0" * 32
        if defect == "wrong-hook":
            guard["registered_targets"]["codex"] = "/installed/legacy/run-guard.sh"
        if defect == "missing-marker":
            guard["status_output"] = controls.store(b"run: none\ncodex: registered\n")
        resume["guard"] = controls.store(encode(guard))
    with pytest.raises(rehearsal.EvidenceError, match="guard|writer block"):
        replay(controls.write(), rehearsal.RECOVERY)


def test_resume_verifies_new_profile_and_uses_guard_from_that_profile(controls):
    meta, events, sources = controls.row(rehearsal.RECOVERY, "codex")
    install = json.loads((controls.root / meta["installation"]).read_bytes())
    install["profile"] += "-replacement"
    receipt = controls.store(encode(install))
    profile = install["profile"]
    events["reconcile"]["installation"] = receipt
    launch = sources["reconcile"]
    launch.update(profile=profile, installation=receipt, resolved_entry=profile + "/" + rehearsal.ENTRY)
    with pytest.raises(rehearsal.EvidenceError, match="guard source mismatch"):
        replay(controls.write(), rehearsal.RECOVERY)
    guard = json.loads((controls.root / launch["guard"]).read_bytes())
    guard.update(profile=profile, resolved_guard=profile + "/" + rehearsal.GUARD,
                 registered_targets={h: profile + "/" + rehearsal.GUARD for h in ("codex", "claude")})
    launch["guard"] = controls.store(encode(guard))
    assert replay(controls.write(), rehearsal.RECOVERY) == controls.pin
