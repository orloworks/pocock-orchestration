"""Exercise the T3 result check through its command-line entry point."""

import json
import subprocess
from pathlib import Path

import pytest

CHECK = Path(__file__).resolve().parents[1] / "skills/autopilot/bin/check-result"
BASE = "a" * 40
HEAD = "b" * 40


def assignment(role="builder", **fields):
    record = {
        "version": 1,
        "assignment_id": "run-ticket-attempt",
        "role": role,
        "revision": HEAD if role == "reviewer" else BASE,
    }
    if role == "builder":
        record["tdd_required"] = True
    if role == "reviewer":
        record["base"] = BASE
    return {**record, **fields}


def result(record, evidence, status="completed", **fields):
    return {
        "version": 1,
        "assignment_id": record["assignment_id"],
        "revision": record["revision"],
        "status": status,
        "evidence": evidence,
        **fields,
    }


def run(tmp_path, record, output):
    path = tmp_path / "assignment.json"
    path.write_text(json.dumps(record))
    assert CHECK.is_file(), "portable result checker is missing"
    return subprocess.run([CHECK, path], input=output, text=True, capture_output=True)


@pytest.mark.parametrize(
    ("role", "evidence", "header"),
    [
        (
            "builder",
            {
                "candidate": HEAD,
                "checks": ["pytest passed"],
                "reproduced_failures": ["test_total: expected 3, got 0"],
            },
            "",
        ),
        (
            "tdd-worker",
            {"test": "test_total", "expected_failure": "expected 3, got 0"},
            "",
        ),
        ("fixer", {"candidate": HEAD, "checks": ["pytest passed"]}, ""),
        (
            "reviewer",
            {"findings": ["total.py:10 violates criterion 2"]},
            f"Review of {HEAD} against {BASE}: FINDINGS\n",
        ),
        ("reviewer", {"findings": []}, f"Review of {HEAD} against {BASE}: CLEAN\n"),
        ("arbiter", {"ruling": "uphold", "check": "pytest test_total failed"}, ""),
        ("planner", {"summary": "Plan and dependencies attached"}, ""),
    ],
)
def test_completed_results(tmp_path, role, evidence, header):
    record = assignment(role)
    checked = run(tmp_path, record, header + json.dumps(result(record, evidence)))
    assert checked.returncode == 0, checked.stderr
    assert checked.stdout.startswith("check-result: accepted completed")


@pytest.mark.parametrize("status", ["blocked", "failed"])
def test_noncompleted_result_names_reason(tmp_path, status):
    record = assignment()
    checked = run(
        tmp_path,
        record,
        json.dumps(result(record, {}, status, reason="missing helper")),
    )
    assert checked.returncode == 0, checked.stderr
    assert f"accepted {status}" in checked.stdout


def test_builder_without_tdd_uses_its_own_checks(tmp_path):
    record = assignment(tdd_required=False)
    output = result(record, {"candidate": HEAD, "checks": ["grep passed"]})
    assert run(tmp_path, record, json.dumps(output)).returncode == 0


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"version": True}, "result version"),
        ({"assignment_id": "other"}, "assignment ID"),
        ({"revision": "c" * 40}, "revision"),
        ({"status": []}, "status"),
        ({"status": "blocked"}, "reason"),
        ({"evidence": {}}, "candidate"),
        ({"evidence": {"candidate": "HEAD", "checks": ["passed"]}}, "candidate"),
        ({"evidence": {"candidate": HEAD, "checks": []}}, "checks"),
        ({"evidence": {"candidate": HEAD, "checks": ["passed"]}}, "reproduced failure"),
    ],
)
def test_invalid_results(tmp_path, overrides, message):
    record = assignment()
    output = result(record, {})
    output.update(overrides)
    assert_error(run(tmp_path, record, json.dumps(output)), message)


def assert_error(checked, message):
    assert checked.returncode == 2
    assert len(checked.stderr.splitlines()) == 1
    assert message in checked.stderr
    assert not checked.stdout


@pytest.mark.parametrize(
    ("output", "message"),
    [
        ("{\nnot JSON", "invalid result JSON"),
        ("[]", "result must be an object"),
        ('{"status":"failed","status":"completed"}', "duplicate field"),
    ],
)
def test_malformed_result(tmp_path, output, message):
    assert_error(run(tmp_path, assignment(), output), message)


@pytest.mark.parametrize(
    ("record", "evidence", "header", "message"),
    [
        (assignment("tdd-worker"), {"expected_failure": "assertion"}, "", "test"),
        (assignment("tdd-worker"), {"test": "test_total"}, "", "expected failure"),
        (assignment("arbiter"), {"ruling": "uphold"}, "", "check"),
        (assignment("reviewer"), {"findings": []}, "", "review status line"),
        (
            assignment("reviewer"),
            {"findings": []},
            f"Review of {BASE} against {HEAD}: CLEAN\n",
            "review status line",
        ),
        (
            assignment("reviewer"),
            {"findings": []},
            f"Review of {HEAD} against {BASE}: FINDINGS\n",
            "findings",
        ),
        (
            assignment("reviewer"),
            {"findings": ["blocking"]},
            f"Review of {HEAD} against {BASE}: CLEAN\n",
            "findings",
        ),
    ],
)
def test_invalid_role_evidence(tmp_path, record, evidence, header, message):
    assert_error(
        run(tmp_path, record, header + json.dumps(result(record, evidence))), message
    )


def test_invalid_assignment(tmp_path):
    assert_error(
        run(tmp_path, assignment(revision="main"), "{}"), "assignment revision"
    )


def test_usage_and_missing_record(tmp_path):
    assert CHECK.is_file(), "portable result checker is missing"
    checked = subprocess.run([CHECK], text=True, capture_output=True)
    assert_error(checked, "usage:")
    checked = subprocess.run(
        [CHECK, tmp_path / "missing"], input="{}", text=True, capture_output=True
    )
    assert_error(checked, "assignment")


@pytest.mark.parametrize(
    "role", ["builder", "fixer", "tdd-worker", "reviewer", "arbiter"]
)
def test_portable_worker_examples_pass_the_checker(tmp_path, role):
    guide = CHECK.parent.parent.joinpath("T3.md").read_text()
    examples = guide.split("### Result examples\n", 1)
    assert len(examples) == 2, "portable brief needs checker-backed examples"
    section = examples[1].split("## Route editor", 1)[0]
    samples = json.loads(section.split("```json\n", 1)[1].split("\n```", 1)[0])
    sample = samples[role]
    header = f"Review of {HEAD} against {BASE}: CLEAN\n" if role == "reviewer" else ""
    checked = run(tmp_path, assignment(role), header + json.dumps(sample))
    assert checked.returncode == 0, checked.stderr
    assert "accepted completed" in checked.stdout
