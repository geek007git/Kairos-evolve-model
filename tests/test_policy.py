"""Prove that policy violations are detected without executing source fixtures."""
import json
import shutil
from pathlib import Path

import pytest

from tools.check_policy import check

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def policy_repo(tmp_path):
    target = tmp_path / "policy-repo"
    target.mkdir()
    for name in ("AGENTS.md", "AI_DLC.md"):
        shutil.copyfile(ROOT / name, target / name)
    for name in ("docs", "policy", "tests", "kairos_eval", ".github"):
        shutil.copytree(ROOT / name, target / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return target


def failed_checks(report):
    return {item["check"] for item in report["checks"] if item["status"] == "FAIL"}


def test_current_policy_invariants_pass():
    report = check(ROOT)
    assert report["status"] == "AUTO_CHECKS_PASSED", report


def test_rubric_drift_is_rejected(policy_repo):
    rubric = policy_repo / "kairos_eval/rubric.py"
    rubric.write_text(rubric.read_text(encoding="utf-8").replace('"maximum": 15', '"maximum": 16', 1), encoding="utf-8")
    assert "official_rubric" in failed_checks(check(policy_repo))


def test_execution_api_alias_is_rejected(policy_repo):
    (policy_repo / "kairos_eval/unsafe_fixture.py").write_text('from os import system as run_submission\ndef run():\n    run_submission("untrusted-command")\n', encoding="utf-8")
    assert "limited_execution_network_boundaries" in failed_checks(check(policy_repo))


def test_unapproved_network_destination_is_rejected(policy_repo):
    (policy_repo / "kairos_eval/unsafe_network_fixture.py").write_text("from .network import request\ndef fetch():\n    return request('https://not-approved.invalid', hosts={'not-approved.invalid'})\n", encoding="utf-8")
    assert "limited_execution_network_boundaries" in failed_checks(check(policy_repo))


def test_missing_regression_reference_is_rejected(policy_repo):
    path = policy_repo / "policy/evaluation_contract.json"
    contract = json.loads(path.read_text(encoding="utf-8"))
    contract["rules"][0]["tests"] = ["tests/test_evaluation.py::test_does_not_exist"]
    path.write_text(json.dumps(contract), encoding="utf-8")
    assert "regression_test_references" in failed_checks(check(policy_repo))


def test_disabled_regression_test_is_rejected(policy_repo):
    path = policy_repo / "tests/test_evaluation.py"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("def test_invalid_score_values_rejected", '@pytest.mark.skip(reason="hide a regression")\ndef test_invalid_score_values_rejected'), encoding="utf-8")
    assert "regression_test_references" in failed_checks(check(policy_repo))


def test_checker_retains_manual_review_requirement():
    report = check(ROOT)
    assert report["manual_review_required"] is True
    assert len(report["manual_rules"]) == 16
    assert "complete compliance" in report["notice"]
    assert report["status"] != "COMPLIANT"


def test_missing_rule_is_rejected(policy_repo):
    path = policy_repo / "AI_DLC.md"
    path.write_text(path.read_text(encoding="utf-8").replace("### KAI-008", "### Removed-008"), encoding="utf-8")
    assert "instruction_documents" in failed_checks(check(policy_repo))


def test_policy_check_parses_but_never_imports_source(policy_repo):
    (policy_repo / "kairos_eval/do_not_import_fixture.py").write_text('raise AssertionError("Policy checks must not import evaluator source")\n', encoding="utf-8")
    assert check(policy_repo)["status"] == "AUTO_CHECKS_PASSED"

