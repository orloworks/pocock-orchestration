"""Acceptance entry points for the three observed-evidence measures.

The approved shell checks fail on an absent/empty index before invoking pytest.
A checkout without published observations can still run the regression suite.
"""
import sys
from pathlib import Path

import pytest

EVIDENCE = Path(__file__).resolve().parents[1] / "benchmarks" / "autopilot-dogfood"
sys.path.insert(0, str(EVIDENCE))


def observed_index(filename, request):
    path = EVIDENCE / filename
    if not path.is_file():
        reason = f"No observed {filename} published in this revision"
        if any(Path(arg.split("::")[0]).name == Path(__file__).name for arg in request.config.args):
            pytest.fail(reason)
        pytest.skip(reason)
    return path


def test_charter_to_app_evidence(request):
    index = observed_index("rehearsals.jsonl", request)
    from rehearsal import validate_rehearsals

    validate_rehearsals(index, "charter-to-app")


def test_recovery_review_and_retrospective_evidence(request):
    index = observed_index("rehearsals.jsonl", request)
    from rehearsal import validate_rehearsals

    validate_rehearsals(index, "recovery-review-retro")


def test_benchmark_matrix_and_decision(request):
    observed_index("trials.jsonl", request)
    from scorer import score

    result = score(EVIDENCE)
    assert result["verdict"] in {"promote", "retain"}, result
