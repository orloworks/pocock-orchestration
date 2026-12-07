"""Exercise the per-assignment usage reader through its command-line entry point."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

USAGE = Path(__file__).resolve().parents[1] / "skills/autopilot/bin/usage"
FIXTURES = Path(__file__).resolve().parent / "fixtures/usage"


def run(*args, codex=FIXTURES / "codex", claude=FIXTURES / "claude"):
    assert USAGE.is_file(), "usage reader is missing"
    env = {**os.environ, "USAGE_CODEX_ROOT": str(codex), "USAGE_CLAUDE_ROOT": str(claude)}
    checked = subprocess.run([USAGE, *args], text=True, capture_output=True, env=env)
    assert "SENTINEL" not in checked.stdout + checked.stderr, "printed log content"
    return checked


def assert_error(checked, message):
    assert checked.returncode == 2
    assert len(checked.stderr.splitlines()) == 1
    assert message in checked.stderr
    assert not checked.stdout


def report(assignment_id):
    checked = run(assignment_id)
    assert checked.returncode == 0, checked.stderr
    assert len(checked.stdout.splitlines()) == 1
    return json.loads(checked.stdout)


def test_codex_session_uses_last_cumulative_count():
    path = FIXTURES / "codex/2026/12/05/rollout-2026-12-05T10-00-00-fixture-a.jsonl"
    assert report("asg-codex-1") == {
        "provider": "codex",
        "model": "gpt-fixture-model",
        "session_file": str(path),
        "uncached_input": 2000,
        "cache_read": 3000,
        "cache_write": 1500,
        "output": 400,
        "reasoning_output": 150,
        "first_turn_cache_write": 800,
        "first_turn_cache_read": 200,
        "quota": {"primary": {"used_percent": 3.5, "window_minutes": 300}},
    }


def test_codex_null_info_is_skipped_and_unlogged_counters_are_absent():
    # fixture b: info null before and after the counts, no cache-write key, no quota
    got = report("asg-codex-2")
    assert got["model"] == "gpt-fixture-older"
    assert (got["uncached_input"], got["cache_read"], got["output"]) == (300, 600, 70)
    assert got["reasoning_output"] == 10
    assert got["cache_write"] == got["first_turn_cache_write"] == "absent"
    assert got["first_turn_cache_read"] == 100
    assert got["quota"] == "absent"


@pytest.mark.parametrize(
    ("assignment_id", "name", "model", "counters"),
    [
        # the lead names both; the builder's brief names its TDD worker and its
        # final result embeds the TDD worker's result after its own key
        ("asg-pilot-build", "fixture-build", "gpt-fixture-model", (600, 300, 0, 30, 12)),
        # a forked child names its ID only in the history copied from the builder,
        # which also holds the builder's earlier result
        ("asg-pilot-tdd", "fixture-tdd", "gpt-fixture-mini", (450, 250, 0, 60, 25)),
    ],
)
def test_each_id_resolves_to_the_worker_that_returns_it(
    assignment_id, name, model, counters
):
    got = report(assignment_id)
    assert got["session_file"].endswith(f"-{name}.jsonl")
    assert got["model"] == model
    keys = ("uncached_input", "cache_read", "cache_write", "output", "reasoning_output")
    assert tuple(got[key] for key in keys) == counters


CLAUDE_SESSION = (
    FIXTURES / "claude/-fixture-project/11111111-1111-4111-8111-111111111111.jsonl"
)


def test_claude_session_counts_each_message_id_once():
    # two messages, each logged twice, then a client-written <synthetic> one
    assert report("asg-claude-1") == {
        "provider": "claude",
        "model": "claude-fixture-model",
        "session_file": str(CLAUDE_SESSION),
        "uncached_input": 13,
        "cache_read": 5000,
        "cache_write": 5200,
        "output": 150,
        "reasoning_output": 40,
        "first_turn_cache_write": 5000,
        "first_turn_cache_read": 0,
        "quota": "absent",
    }


@pytest.mark.parametrize(
    "assignment_id",
    [
        "asg-missing",
        "asg-lead-mention",  # only in the lead log, after its first turn
        "asg-later-only",  # only after the first usage record of both sessions
    ],
)
def test_no_session_starts_with_the_id(assignment_id):
    assert_error(run(assignment_id), "no session")


def test_sessions_that_only_name_the_id_are_not_its_worker():
    # the lead and a builder brief both name it; its result key appears only
    # in a tool input, a tool result and a user turn, never in assistant text
    assert_error(run("asg-never-returned"), "2 sessions start with that ID and none")


def test_one_session_that_only_names_the_id_is_not_its_worker():
    # the worker ran elsewhere; only the builder brief on this machine names it
    assert_error(run("asg-remote-check"), "1 session starts with that ID and none")


def test_missing_roots_match_nothing(tmp_path):
    checked = run("asg-codex-1", codex=tmp_path / "none", claude=tmp_path / "none")
    assert_error(checked, "no session")


def test_more_than_one_session_starts_with_the_id(tmp_path):
    for project in ("-one", "-two"):
        (tmp_path / project).mkdir()
        shutil.copy(CLAUDE_SESSION, tmp_path / project)
    assert_error(run("asg-claude-1", claude=tmp_path), "2 sessions")


def test_log_that_vanishes_during_the_scan_is_skipped(tmp_path):
    (tmp_path / "-one").mkdir()
    shutil.copy(CLAUDE_SESSION, tmp_path / "-one")
    (tmp_path / "-one/gone.jsonl").symlink_to(tmp_path / "deleted.jsonl")
    checked = run("asg-claude-1", claude=tmp_path)
    assert checked.returncode == 0, checked.stderr
    assert json.loads(checked.stdout)["output"] == 150


def test_unreadable_log(tmp_path):
    (tmp_path / "-one").mkdir()
    locked = tmp_path / "-one/locked.jsonl"
    shutil.copy(CLAUDE_SESSION, locked)
    locked.chmod(0)
    try:
        assert_error(run("asg-claude-1", claude=tmp_path), "cannot read")
    finally:
        locked.chmod(0o600)


def test_claude_counter_missing_from_any_message_is_absent_not_zero():
    # one message has no output_tokens_details, the other no cache-creation count
    got = report("asg-claude-absent")
    assert got["reasoning_output"] == got["cache_write"] == "absent"
    assert (got["uncached_input"], got["cache_read"], got["output"]) == (6, 300, 20)
    assert (got["first_turn_cache_write"], got["first_turn_cache_read"]) == (300, 0)


def test_claude_subagent_transcript_is_its_own_session():
    # its parent's brief names the ID and passes it in a tool call, not as text
    got = report("asg-claude-tdd")
    assert got["session_file"] == str(
        CLAUDE_SESSION.with_suffix("") / "subagents/agent-fixture-tdd.jsonl"
    )
    assert got["model"] == "claude-fixture-small"
    assert (got["uncached_input"], got["cache_write"], got["output"]) == (7, 900, 60)
    assert got["reasoning_output"] == 12


@pytest.mark.parametrize(
    ("assignment_id", "expected"),
    [
        # ids that are objects or lists count as missing: each message once
        (
            "asg-claude-malformed",
            {"model": "claude-fixture-model", "uncached_input": 2, "output": 6},
        ),
        # a non-object usage before the prompt does not end the first turn
        (
            "asg-codex-malformed",
            {"model": "absent", "uncached_input": "absent", "output": 5},
        ),
    ],
)
def test_malformed_rows_never_raise(assignment_id, expected):
    checked = run(assignment_id)
    assert "Traceback" not in checked.stderr
    assert checked.returncode == 0, checked.stderr
    got = json.loads(checked.stdout)
    assert {key: got[key] for key in expected} == expected


@pytest.mark.parametrize("args", [(), ("asg-codex-1", "extra")])
def test_bad_usage(args):
    assert_error(run(*args), "usage:")
