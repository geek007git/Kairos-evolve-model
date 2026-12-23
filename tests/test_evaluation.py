import copy
import json

import pytest

from kairos_eval.ai import evidence_bundle, score_evaluation
from kairos_eval.engine import add_observation, source_chunks
from kairos_eval.reports import export_report, public_record
from kairos_eval.rubric import CRITERIA, disagreements, empty_scores, score_total, validate_scores


def complete_scores(evaluation):
    witness = add_observation(evaluation, kind="witness", categories=[c["id"] for c in CRITERIA],
                              text="Judge observed core workflow, verified problem evidence and reviewed architecture.", actor="Judge")
    pitch = add_observation(evaluation, kind="presentation", categories=["presentation"],
                            text="Witnessed live demo and clear answers to implementation questions.", actor="Judge")
    return [{"criterion": c["id"], "score": c["maximum"] * .75, "anchor": 3,
             "reason": "Strong observed evidence; remaining limitations discussed.",
             "evidence_ids": [pitch["id"] if c["id"] == "presentation" else witness["id"]]} for c in CRITERIA]


def test_static_analysis_does_not_make_up_scores(workspace):
    store, submission, evaluation = workspace
    assert score_total(evaluation["scores"]) is None
    assert evaluation["summary"]["file_counts"]["static_scanned"] == 2
    assert evaluation["ai_runs"] == []
    assert "Not executed" in evaluation["summary"]["execution"]


def test_source_chunks_include_the_end_of_large_files():
    lines = [f"line_{i}" for i in range(1000)]
    chunks = source_chunks(lines)
    assert sum(end - start + 1 for start, end, text in chunks) == 1000
    assert chunks[-1][1] == 1000
    assert "line_999" in chunks[-1][2]


def test_long_lines_not_mislabeled_as_reviewed():
    chunks = source_chunks(["first", "x" * 6000, "last"])
    assert chunks == [(1, 1, "first"), (3, 3, "last")]


def test_invalid_and_cross_evaluation_citations_rejected(workspace):
    store, submission, evaluation = workspace
    scores = complete_scores(evaluation)
    scores[0]["evidence_ids"] = ["does_not_exist"]
    with pytest.raises(ValueError, match="outside"):
        validate_scores(scores, evaluation["evidence"])


def test_claims_do_not_justify_scores(workspace):
    _, _, evaluation = workspace
    scores = complete_scores(evaluation)
    scores[0]["evidence_ids"] = ["claim_problem"]
    with pytest.raises(ValueError, match="observed"):
        validate_scores(scores, evaluation["evidence"])


def test_claim_cannot_be_relabelled_as_observed_to_justify_score(workspace):
    _, _, evaluation = workspace
    with pytest.raises(ValueError, match="claims cannot"):
        add_observation(evaluation, kind="claim", categories=["problem"], text="We solved it", actor="Participant", status="observed")
    scores = complete_scores(evaluation)
    claim = next(e for e in evaluation["evidence"] if e["id"] == "claim_problem")
    claim["status"] = "observed"  # Older or altered records must fail approval too.
    scores[0]["evidence_ids"] = [claim["id"]]
    with pytest.raises(ValueError, match="participant claims"):
        validate_scores(scores, evaluation["evidence"])


def test_prototype_cannot_be_scored_from_source_alone(workspace):
    _, _, evaluation = workspace
    scores = complete_scores(evaluation)
    src = next(e for e in evaluation["evidence"] if e["kind"] == "source")
    src["categories"].append("prototype")
    scores[2]["evidence_ids"] = [src["id"]]
    with pytest.raises(ValueError, match="witnessed"):
        validate_scores(scores, evaluation["evidence"])


def test_presentation_requires_presentation_evidence(workspace):
    _, _, evaluation = workspace
    scores = complete_scores(evaluation)
    witness = next(e for e in evaluation["evidence"] if e["kind"] == "witness")
    scores[5]["evidence_ids"] = [witness["id"]]
    with pytest.raises(ValueError, match="witnessed"):
        validate_scores(scores, evaluation["evidence"])


def test_missing_category_total_is_pending(workspace):
    _, _, evaluation = workspace
    scores = complete_scores(evaluation)
    assert score_total(scores) == 75
    scores[2]["score"] = None
    scores[2]["anchor"] = None
    assert score_total(scores) is None


@pytest.mark.parametrize("bad", [True, float("nan"), float("inf"), -1, 200])
def test_invalid_score_values_rejected(workspace, bad):
    _, _, evaluation = workspace
    scores = complete_scores(evaluation)
    scores[0]["score"] = bad
    with pytest.raises(ValueError, match="range"):
        validate_scores(scores, evaluation["evidence"])


def test_real_source_line_citations_only(workspace):
    _, _, evaluation = workspace
    with pytest.raises(ValueError, match="real lines"):
        add_observation(evaluation, kind="source", categories=["technical"], text="Read source", actor="Judge", path="../../secret", start_line=1, end_line=2)
    with pytest.raises(ValueError, match="real lines"):
        add_observation(evaluation, kind="source", categories=["technical"], text="Read source", actor="Judge", path="main.py", start_line=1, end_line=999)


def test_approval_requires_complete_evidence_and_authentication(workspace):
    store, _, evaluation = workspace
    store.setup_judge("judge-password-123")
    with pytest.raises(ValueError, match="passphrase"):
        store.approve(evaluation["id"], empty_scores(), "Judge", "wrong", "Review complete")
    with pytest.raises(ValueError, match="All six"):
        store.approve(evaluation["id"], empty_scores(), "Judge", "judge-password-123", "Review complete")
    scores = complete_scores(evaluation)
    store.save_evaluation(evaluation)
    record = store.approve(evaluation["id"], scores, "Judge", "judge-password-123", "Evidence checked")
    assert score_total(record["scores"]) == 75
    with pytest.raises(ValueError, match="frozen"):
        store.save_evaluation(evaluation)
    with pytest.raises(ValueError, match="Already approved"):
        store.approve(evaluation["id"], scores, "Judge", "judge-password-123", "Again")


def test_recused_judge_cannot_approve(workspace):
    store, _, evaluation = workspace
    store.setup_judge("judge-password-123")
    scores = complete_scores(evaluation)
    store.save_evaluation(evaluation)
    with pytest.raises(ValueError, match="recused"):
        store.approve(evaluation["id"], scores, "Judge", "judge-password-123", "Conflict", recused=True)


def test_judge_draft_preserves_attribution_and_reason(workspace):
    store, _, evaluation = workspace
    store.setup_judge("judge-password-123")
    evaluation["scores"] = complete_scores(evaluation)
    store.save_judge_draft(evaluation, "Independent judge", "judge-password-123", "Checked the new evidence")
    entry = next(a for a in store.audit("judge-password-123") if a["action"] == "judge_draft_saved")
    assert entry["actor"] == "Independent judge"
    assert "Checked the new evidence" in entry["detail"]
    assert score_total(store.evaluation(evaluation["id"])["scores"]) == 75


def test_private_integrity_never_leaks_into_public_export(workspace, tmp_path):
    store, _, evaluation = workspace
    store.setup_judge("judge-password-123")
    store.save_integrity(evaluation["id"], 87, "Private judge", "judge-password-123", "SECRET-INTEGRITY-RATIONALE")
    evaluation["integrity"] = {"score": 87, "reason": "SECRET-INTEGRITY-RATIONALE"}
    public = public_record(evaluation)
    assert "SECRET-INTEGRITY" not in json.dumps(public)
    path = export_report(tmp_path / "report.html", evaluation)
    text = path.read_text(encoding="utf-8")
    assert "SECRET-INTEGRITY" not in text
    assert "Pending evidence" in text
    assert str(store.root) not in text


def test_html_escapes_submission_content(workspace, tmp_path):
    _, _, evaluation = workspace
    evaluation["evidence"][0]["text"] = '<script>alert("bad")</script>'
    text = export_report(tmp_path / "report.html", evaluation).read_text(encoding="utf-8")
    assert "<script>" not in text
    assert "&lt;script&gt;" in text


def test_ai_pipeline_two_passes_with_mocked_provider(workspace, monkeypatch):
    _, _, evaluation = workspace
    calls = []
    def mock_request(url, **kwargs):
        calls.append(kwargs["payload"])
        return json.dumps({"status": "completed", "id": f"test_{len(calls)}", "model": "test-model", "usage": {},
                           "output": [{"type": "message", "content": [{"type": "output_text", "text": json.dumps({"scores": empty_scores(), "summary": "Evidence insufficient", "questions": ["Demonstrate the workflow"]})}]}]}).encode()
    monkeypatch.setattr("kairos_eval.ai.request", mock_request)
    result = score_evaluation(evaluation, "Software", "test-model", "test-key")
    assert len(calls) == 2
    assert calls[0]["store"] is False
    assert len(result["ai_runs"]) == 1
    assert score_total(result["scores"]) is None
    assert "Test project" not in calls[0]["input"]


def test_invalid_second_ai_pass_preserves_previous_scores(workspace, monkeypatch):
    _, _, evaluation = workspace
    initial = copy.deepcopy(evaluation)
    call_count = 0
    def fail_second(model, key, bundle, rubric, kind, attempt):
        nonlocal call_count
        call_count += 1
        if attempt == 2:
            raise ValueError("Model output failed validation")
        return {"assessment": {"scores": empty_scores()}, "model": model}
    monkeypatch.setattr("kairos_eval.ai._call", fail_second)
    with pytest.raises(ValueError):
        score_evaluation(evaluation, "Software", "test-model", "key")
    assert call_count == 2
    assert evaluation == initial


def test_budget_and_omissions_are_explicit(workspace):
    _, _, evaluation = workspace
    selected, coverage = evidence_bundle(evaluation, budget=600)
    assert coverage["characters"] <= 600
    assert len(selected) + len(coverage["excluded_ids"]) == len(evaluation["evidence"])


def test_job_recovery_preserves_attempt(workspace):
    store, submission, _ = workspace
    job_id = store.job(submission["id"])
    store.recover_jobs()
    with store.connect() as db:
        row = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    assert row["status"] == "interrupted"


def test_new_evidence_invalidates_existing_proposal(workspace):
    _, _, evaluation = workspace
    evaluation["scores"] = complete_scores(evaluation)
    assert score_total(evaluation["scores"]) == 75
    add_observation(evaluation, kind="witness", categories=["prototype"], text="A new failed workflow", actor="Judge")
    assert score_total(evaluation["scores"]) is None

