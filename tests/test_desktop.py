"""Real Qt widget workflow. Observations are synthetic test fixtures, not real judging."""
import time
from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog, QFileDialog, QTableWidget

from kairos_eval.app import MainWindow
from kairos_eval.dialogs import JudgeDialog, ObservationDialog, SettingsDialog, SubmissionDialog
from kairos_eval.rubric import CRITERIA, score_total
from kairos_eval.theme import STYLE


@pytest.fixture(scope="module")
def app():
    app = QApplication.instance() or QApplication([])
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    return app


def wait_for(app, predicate, timeout=12):
    end = time.monotonic() + timeout
    while not predicate() and time.monotonic() < end:
        app.processEvents()
        time.sleep(.01)
    assert predicate(), "Desktop operation did not complete in time"


def test_desktop_inspection_evidence_judging_export_and_reopen(app, tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    (source / "api.py").write_text("def status():\n    return {'ok': True}\n", encoding="utf-8")
    window = MainWindow(tmp_path / "data")
    window.show()
    app.processEvents()
    dialog = SubmissionDialog(window)
    dialog.title.setText("Qt end-to-end fixture")
    dialog.source.setText(str(source))
    dialog.problem.setPlainText("Synthetic test problem, not a real participant claim")
    dialog.accept()
    assert dialog.result() == QDialog.DialogCode.Accepted
    submission = window.store.add_submission(dialog.data())
    window.refresh_submissions(submission["id"])
    QTest.mouseClick(window.inspect_button, Qt.MouseButton.LeftButton)
    wait_for(app, lambda: not window.busy)
    assert window.current_evaluation
    assert window.stack.currentIndex() == 1
    assert window.metric_labels[0].text() == "Pending"
    assert window.file_tree.topLevelItemCount() == 1
    window.file_tree.setCurrentItem(window.file_tree.topLevelItem(0))
    assert "def status" in window.code.toPlainText()
    for kind in ("witness", "presentation"):
        observation = ObservationDialog(window.current_evaluation, window.store.root, window)
        observation.kind.setCurrentIndex(observation.kind.findData(kind))
        observation.actor.setText("Synthetic Qt test observer")
        observation.text.setPlainText("Synthetic evidence for testing UI persistence and score validation only.")
        for cid, checkbox in observation.categories:
            checkbox.setChecked(True)
        observation.accept()
        assert observation.result() == QDialog.DialogCode.Accepted
    window.store.save_evaluation(window.current_evaluation)
    settings = SettingsDialog(window.store, parent=window)
    settings.judge.setText("qt-test-passphrase")
    settings.accept()
    assert window.store.authenticate("qt-test-passphrase")
    judge = JudgeDialog(window.store, window.current_evaluation, window)
    for criterion, fields in zip(CRITERIA, judge.fields):
        cid, pending, spin, anchor, reason, refs = fields
        pending.setChecked(False)
        spin.setValue(criterion["maximum"] * .8)
        anchor.setCurrentIndex(3)
        reason.setPlainText("Synthetic evidence supports this test score. Not a real evaluation.")
        for index in range(refs.count()):
            refs.item(index).setSelected(True)
    judge.actor.setText("Synthetic Qt test judge")
    judge.password.setText("qt-test-passphrase")
    judge.reason.setText("Automated UI fixture approval, not a competition score")
    judge.save(True)
    assert judge.result() == QDialog.DialogCode.Accepted
    approval = window.store.approval(window.current_evaluation["id"])
    assert score_total(approval["scores"]) == 80
    window.render()
    assert window.metric_labels[0].text() == "80 / 100"
    assert not window.evidence_button.isEnabled()
    assert not window.ai_button.isEnabled()
    export = tmp_path / "report.html"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: (str(export), "HTML report (*.html)"))
    window.export()
    assert "80 / 100" in export.read_text(encoding="utf-8")
    window.close()
    reopened = MainWindow(tmp_path / "data")
    assert reopened.current_submission["id"] == submission["id"]
    assert reopened.metric_labels[0].text() == "80 / 100"
    reopened.store.save_integrity(reopened.current_evaluation["id"], 93, "Test judge", "qt-test-passphrase", "Private fixture rationale")
    comparison = {}
    def inspect_comparison(dialog):
        table = dialog.findChild(QTableWidget)
        comparison["rows"] = table.rowCount()
        comparison["values"] = [table.item(0, c).text() for c in range(table.columnCount())]
        return QDialog.DialogCode.Rejected
    monkeypatch.setattr(QDialog, "exec", inspect_comparison)
    reopened.compare()
    assert comparison["rows"] == 1
    assert comparison["values"][-1] == "80"
    assert "93" not in comparison["values"]
    reopened.close()


def test_human_mode_hides_ai_and_does_not_invoke_provider(app, tmp_path, monkeypatch):
    window = MainWindow(tmp_path / "human-default")
    window.show()
    app.processEvents()
    assert window.ai_button.isHidden()
    assert not window.store.setting("ai_suggestions_enabled", False)
    assert "Judging Console" in window.windowTitle()
    dialog = SettingsDialog(window.store, parent=window)
    assert dialog.cloud_group.isHidden()
    dialog.ai_enabled.setChecked(True)
    assert not dialog.cloud_group.isHidden()
    dialog.ai_enabled.setChecked(False)
    dialog.accept()
    assert not window.store.setting("cloud_consent", False)
    monkeypatch.setattr("kairos_eval.app.score_evaluation", lambda *a, **k: pytest.fail("Human mode must not call AI"))
    window.current_evaluation = {"id": "fixture"}
    window.assess_ai()
    window.current_evaluation = None
    window.close()


def test_claim_entry_cannot_be_marked_observed(app, workspace):
    _, _, evaluation = workspace
    dialog = ObservationDialog(evaluation, Path(evaluation["snapshot"]["root"]).parent.parent)
    dialog.kind.setCurrentIndex(dialog.kind.findData("claim"))
    assert dialog.status.currentText() == "claimed"
    assert not dialog.status.isEnabled()
    dialog.kind.setCurrentIndex(dialog.kind.findData("witness"))
    assert dialog.status.isEnabled()
    assert dialog.status.currentText() == "observed"
    dialog.close()

