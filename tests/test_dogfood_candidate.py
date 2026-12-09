"""Exercise the opt-in decision replay against an independent disposable origin."""

import json
import os
import subprocess
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1] / "skills/autopilot-candidate/bin/disposition"
WORK = "refs/remotes/origin/work"
DECISIONS = "autopilot-decisions"


def git(repo, *args):
    return subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgSign=false",
         "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test", *args],
        cwd=repo, check=True, capture_output=True, text=True,
    ).stdout.strip()


@pytest.fixture
def repos(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    origin = tmp_path / "origin.git"
    publisher = tmp_path / "publisher"
    reader = tmp_path / "reader"
    git(tmp_path, "init", "--bare", "--initial-branch=work", str(origin))
    git(tmp_path, "clone", str(origin), str(publisher))
    git(publisher, "commit", "--allow-empty", "-m", "product")
    git(publisher, "push", "origin", "HEAD:work")
    head = git(publisher, "rev-parse", "HEAD")
    git(publisher, "switch", "-c", DECISIONS)
    git(tmp_path, "clone", str(origin), str(reader))
    return publisher, reader, head


def decision(head, **updates):
    return {
        "subject": "pr-1", "head_ref": WORK, "head": head,
        "decision": "clear", "source": "repository checks/run-123", **updates,
    }


def publish(repos, body):
    publisher, reader, _ = repos
    folder = publisher / "decisions"
    folder.mkdir(exist_ok=True)
    (folder / "pr-1.json").write_text(body)
    git(publisher, "add", "decisions/pr-1.json")
    git(publisher, "commit", "-m", "repository decision")
    git(publisher, "push", "origin", f"HEAD:{DECISIONS}")
    git(reader, "fetch", "origin")
    return git(publisher, "rev-parse", "HEAD")


def check(reader, head_ref=WORK):
    return subprocess.run(
        [TOOL, "pr-1", head_ref], cwd=reader, capture_output=True, text=True,
    )


@pytest.mark.parametrize(("repository_decision", "expected", "code"), [
    ("clear", "eligible", 0),
    ("owner-required", "owner-required", 1),
    ("hold", "hold", 1),
])
def test_repository_decides_for_this_head(repos, repository_decision, expected, code):
    _, reader, head = repos
    receipt = publish(repos, json.dumps(decision(head, decision=repository_decision)))
    result = check(reader)
    assert result.returncode == code, result.stderr
    assert json.loads(result.stdout) == {
        "subject": "pr-1", "head_ref": WORK, "head": head, "reviewed": head,
        "source": "repository checks/run-123", "disposition": expected,
        "decision_revision": receipt,
    }


def test_writer_cannot_reuse_approval_or_supply_replacement(repos):
    publisher, reader, head = repos
    authority = publish(repos, json.dumps(decision(head)))
    git(publisher, "switch", "work")
    # The writer can add any decision-shaped file to its own branch.
    (publisher / "decisions").mkdir()
    (publisher / "decisions/pr-1.json").write_text(json.dumps(decision(head)))
    git(publisher, "add", "decisions/pr-1.json")
    git(publisher, "commit", "-m", "later product head")
    git(publisher, "push", "origin", "HEAD:work")
    # Even the previously eligible tracking refs have expired.
    assert check(reader).returncode == 2
    git(reader, "fetch", "origin")
    result = check(reader)
    assert result.returncode == 1
    receipt = json.loads(result.stdout)
    assert receipt["disposition"] == "stale"
    assert receipt["decision_revision"] == authority
    assert receipt["reviewed"] == head
    assert receipt["head"] == git(publisher, "rev-parse", "HEAD")
    # In the lead clone a local tracking ref cannot override the published one.
    git(reader, "update-ref", "refs/remotes/origin/" + DECISIONS, receipt["head"])
    assert check(reader).returncode == 2


def test_revoked_decision_requires_refetch(repos):
    publisher, reader, head = repos
    publish(repos, json.dumps(decision(head)))
    assert check(reader).returncode == 0
    path = publisher / "decisions/pr-1.json"
    path.write_text(json.dumps(decision(head, decision="owner-required")))
    git(publisher, "commit", "-am", "hold for owner")
    git(publisher, "push", "origin", f"HEAD:{DECISIONS}")
    assert check(reader).returncode == 2
    git(reader, "fetch", "origin")
    result = check(reader)
    assert result.returncode == 1
    assert json.loads(result.stdout)["disposition"] == "owner-required"


@pytest.mark.parametrize("change", [
    {"subject": "pr-2"}, {"head_ref": "refs/remotes/origin/other"},
    {"decision": "approved"}, {"head": "HEAD"}, {"source": ""},
])
def test_bad_repository_receipt_fails_closed(repos, change):
    _, reader, head = repos
    publish(repos, json.dumps({**decision(head), **change}))
    result = check(reader)
    assert result.returncode == 2 and not result.stdout
    assert result.stderr.startswith("disposition:")


def test_missing_or_duplicate_decision_fails_closed(repos):
    _, reader, head = repos
    assert check(reader).returncode == 2
    publish(repos, json.dumps(decision(head))[:-1] + ', "decision": "clear"}')
    result = check(reader)
    assert result.returncode == 2 and "duplicate decision" in result.stderr


def test_ref_selection_excludes_writer_local_ref_and_authority(repos):
    _, reader, head = repos
    publish(repos, json.dumps(decision(head)))
    for invalid in ["HEAD", "refs/heads/work", "refs/remotes/origin/autopilot-decisions"]:
        assert check(reader, invalid).returncode == 2


def test_resumed_lead_rechecks_its_own_guard_before_dispatch():
    skill = (TOOL.parents[1] / "SKILL.md").read_text()
    resume = skill.split("## resume <run-id>")[1]
    preflight = resume.index("repeat **Guard preflight**")
    assert preflight < resume.index("Continue **Route ready work**")
    assert "resumed clone and profile" in resume[:preflight]
    assert "fresh writer-harness block" in resume[preflight:]
