"""Exercise the per-assignment usage reader through its command-line entry point."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

USAGE = Path(__file__).resolve().parents[1] / "skills/autopilot/bin/usage"
FIXTURES = Path(__file__).resolve().parent / "fixtures/usage"


def run(
    *args,
    codex=FIXTURES / "codex",
    archived=FIXTURES / "codex-archived",
    claude=FIXTURES / "claude",
):
    assert USAGE.is_file(), "usage reader is missing"
    env = {
        **os.environ,
        "USAGE_CODEX_ROOT": str(codex),
        "USAGE_CODEX_ARCHIVE_ROOT": str(archived),
        "USAGE_CLAUDE_ROOT": str(claude),
    }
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
    got = json.loads(checked.stdout)
    candidates = got.pop("candidates")
    assert got["session_file"] in candidates, "the matched session is one of the candidates"
    return got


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


def test_unforked_child_that_returns_the_id_under_a_candidate_parent():
    # its brief names no ID; only its parent's first turn does, and only
    # session_meta.parent_thread_id links the two
    checked = run("asg-pilot-child")
    assert checked.returncode == 0, checked.stderr
    got = json.loads(checked.stdout)
    assert got["session_file"].endswith("-fixture-child.jsonl")
    assert (got["uncached_input"], got["output"]) == (150, 15)
    assert sorted(Path(path).name for path in got["candidates"]) == [
        "rollout-2026-12-05T12-00-00-fixture-build.jsonl",
        "rollout-2026-12-05T12-06-00-fixture-child.jsonl",
    ]


@pytest.mark.parametrize(
    ("lead", "message"),
    [
        (True, "1 session starts with that ID and none returns"),
        (False, "no session starts with that assignment ID"),
    ],
)
def test_child_whose_parent_is_no_candidate_is_named_not_picked(tmp_path, lead, message):
    # it returns an ID nobody briefed it with; the lead names the ID, its parent does not
    checked = run("asg-orphan", **({} if lead else {"claude": tmp_path}))
    assert_error(checked, message)
    assert "a native child returns it, its parent is no candidate:" in checked.stderr
    assert checked.stderr.count("-fixture-orphan.jsonl") == 1


def test_a_session_that_starts_after_the_match_ends_is_no_candidate():
    # the lead started before the worker and stays; a measurement that reads the
    # logs one second after the worker's last record does not
    checked = run("asg-bounded")
    assert checked.returncode == 0, checked.stderr
    got = json.loads(checked.stdout)
    assert got["session_file"].endswith("-fixture-bounded.jsonl")
    assert sorted(Path(path).name for path in got["candidates"]) == [
        "66666666-6666-4666-8666-666666666666.jsonl",
        "rollout-2026-12-06T09-00-00-fixture-bounded.jsonl",
    ]


CLAUDE_SESSION = (
    FIXTURES / "claude/-fixture-project/11111111-1111-4111-8111-111111111111.jsonl"
)
LEAD_SESSION = (
    FIXTURES / "claude/-fixture-project/22222222-2222-4222-8222-222222222222.jsonl"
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
    checked = run("asg-never-returned")
    assert_error(checked, "2 sessions start with that ID and none")
    assert LEAD_SESSION.name in checked.stderr
    assert "-fixture-a.jsonl" in checked.stderr


def test_one_session_that_only_names_the_id_is_not_its_worker():
    # the worker ran elsewhere; only the builder brief on this machine names it
    checked = run("asg-remote-check")
    assert_error(checked, "1 session starts with that ID and none")
    assert "-fixture-build.jsonl" in checked.stderr


def test_lead_quoting_a_result_first_is_ambiguous_not_a_wrong_pick():
    # a reviewer here quoted another's result first, so no position rule picks
    checked = run("asg-quoted")
    assert_error(checked, "2 sessions start with that ID and 2 return")
    assert LEAD_SESSION.name in checked.stderr
    assert "55555555-5555-4555-8555-555555555555.jsonl" in checked.stderr


def test_archived_codex_threads_are_searched():
    got = report("asg-archived")
    assert got["session_file"] == str(
        FIXTURES / "codex-archived/rollout-2026-12-04T09-00-00-fixture-archived.jsonl"
    )
    assert (got["uncached_input"], got["output"]) == (50, 8)


def test_missing_roots_match_nothing(tmp_path):
    none = tmp_path / "none"
    checked = run("asg-codex-1", codex=none, archived=none, claude=none)
    assert_error(checked, "no session")


def test_more_than_one_session_returns_the_id(tmp_path):
    # a retry that reused the ID, plus a lead that only names it
    for project, session in (("-one", CLAUDE_SESSION), ("-two", CLAUDE_SESSION), ("-lead", LEAD_SESSION)):
        (tmp_path / project).mkdir()
        shutil.copy(session, tmp_path / project)
    checked = run("asg-claude-1", claude=tmp_path)
    assert_error(checked, "3 sessions start with that ID and 2 return")
    for project in ("-one", "-two", "-lead"):
        assert f"{project}/" in checked.stderr


def test_log_that_vanishes_during_the_scan_is_skipped(tmp_path):
    (tmp_path / "-one").mkdir()
    shutil.copy(CLAUDE_SESSION, tmp_path / "-one")
    (tmp_path / "-one/gone.jsonl").symlink_to(tmp_path / "deleted.jsonl")
    checked = run("asg-claude-1", claude=tmp_path)
    assert checked.returncode == 0, checked.stderr
    assert json.loads(checked.stdout)["output"] == 150


def test_deeply_nested_line_is_skipped(tmp_path):
    (tmp_path / "-one").mkdir()
    lines = CLAUDE_SESSION.read_text().splitlines(keepends=True)
    lines.insert(1, "[" * 200_000 + "\n")
    (tmp_path / "-one" / CLAUDE_SESSION.name).write_text("".join(lines))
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


@pytest.mark.parametrize(
    ("name", "provider", "output"),
    [
        ("codex/2026/12/05/rollout-2026-12-05T10-00-00-fixture-a.jsonl", "codex", 400),
        # the forked child: only its own rows count
        ("codex/2026/12/05/rollout-2026-12-05T12-05-00-fixture-tdd.jsonl", "codex", 60),
        # a lead or a retry: any file, matched or not
        ("claude/-fixture-project/22222222-2222-4222-8222-222222222222.jsonl", "claude", 40),
    ],
)
def test_session_option_reads_one_named_file(name, provider, output):
    checked = run("--session", str(FIXTURES / name))
    assert checked.returncode == 0, checked.stderr
    got = json.loads(checked.stdout)
    assert (got["provider"], got["session_file"]) == (provider, str(FIXTURES / name))
    assert got["output"] == output


def test_session_option_on_a_missing_file(tmp_path):
    assert_error(run("--session", str(tmp_path / "rollout-gone.jsonl")), "cannot read")


def test_empty_id_is_rejected():
    # it would be in every first turn
    assert_error(run(""), "empty assignment ID")


@pytest.mark.parametrize(
    "args", [(), ("asg-codex-1", "extra"), ("--session",), ("--session", "a", "b")]
)
def test_bad_usage(args):
    assert_error(run(*args), "usage --session FILE")


def test_a_match_lists_every_session_that_starts_with_the_id():
    # the lead's first turn names asg-claude-1 too: a crashed attempt would look the same
    checked = run("asg-claude-1")
    assert checked.returncode == 0, checked.stderr
    assert sorted(json.loads(checked.stdout)["candidates"]) == sorted(
        [str(CLAUDE_SESSION), str(LEAD_SESSION)]
    )


@pytest.mark.parametrize(
    ("name", "source", "provider"),
    [
        ("rollout-x.jsonl", CLAUDE_SESSION, "codex"),  # a Claude log named like Codex
        ("empty.jsonl", None, "claude"),
    ],
)
def test_session_option_needs_a_usage_record(tmp_path, name, source, provider):
    path = tmp_path / name
    path.write_text(source.read_text() if source else "")
    assert_error(run("--session", str(path)), f"no {provider} usage record in")
