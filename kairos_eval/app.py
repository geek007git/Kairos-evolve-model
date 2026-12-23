import argparse
import copy
import html
import os
import sys
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Qt, Signal, QTimer
from PySide6.QtGui import QColor, QSyntaxHighlighter, QTextCharFormat, QCloseEvent
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QComboBox, QDialog, QDialogButtonBox,
    QDoubleSpinBox, QFileDialog, QFormLayout, QFrame, QHBoxLayout, QHeaderView, QInputDialog, QLabel,
    QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar,
    QPushButton, QSplitter, QStackedWidget, QTabWidget, QTableWidget, QTableWidgetItem, QTextBrowser,
    QTextEdit, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from .ai import evidence_bundle, score_evaluation
from .dialogs import JudgeDialog, ObservationDialog, SettingsDialog, SubmissionDialog, line
from .engine import inspect_submission
from .reports import export_report
from .rubric import BY_ID, CHECKPOINTS, CRITERIA, RULES_URL, score_total
from .store import Store
from .theme import STYLE


class Signals(QObject):
    progress = Signal(str)
    result = Signal(object)
    error = Signal(str)


class Task(QRunnable):
    def __init__(self, fn):
        super().__init__()
        self.fn, self.signals = fn, Signals()

    def run(self):
        try:
            self.signals.result.emit(self.fn(self.signals.progress.emit))
        except Exception as exc:
            # UI errors omit traceback and credential-bearing request details.
            self.signals.error.emit(f"{type(exc).__name__}: {exc}")


def label(text, name=None, wrap=False):
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    if name:
        widget.setObjectName(name)
    widget.setWordWrap(wrap)
    return widget


def button(text, callback, primary=False):
    widget = QPushButton(text)
    if primary:
        widget.setObjectName("primary")
    widget.clicked.connect(callback)
    return widget


def card(title, value, detail):
    frame = QFrame()
    frame.setObjectName("card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(20, 16, 20, 16)
    layout.addWidget(label(title.upper(), "eyebrow"))
    metric = label(value, "metric")
    layout.addWidget(metric)
    layout.addWidget(label(detail, "subtitle", True))
    return frame, metric


class CodeHighlighter(QSyntaxHighlighter):
    def highlightBlock(self, text):
        import re
        for pattern, color in [(r"\b(def|class|return|import|from|if|else|for|while|const|let|function|async|await|export|try|except|raise|True|False|None|null)\b", "#000080"),
                               (r'"[^"\n]*"|\x27[^\x27\n]*\x27', "#008000"), (r"#.*$|//.*$", "#808080")]:
            fmt = QTextCharFormat()
            fmt.setForeground(QColor(color))
            for match in re.finditer(pattern, text):
                self.setFormat(match.start(), match.end() - match.start(), fmt)


class MainWindow(QMainWindow):
    def __init__(self, data_dir):
        super().__init__()
        self.store = Store(data_dir)
        self.store.recover_jobs()
        self.current_submission = None
        self.current_evaluation = None
        self.session_key = ""
        self.busy = False
        self.task = None
        self.job_id = None
        self.setWindowTitle("KAIROS 2027 · Judging Console")
        self.resize(1450, 940)
        self.setMinimumSize(1100, 740)
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(1)
        self.build_ui()
        self.build_menus()
        self.refresh_submissions()
        self.statusBar().showMessage("LOCAL WORKSPACE     /     No participant code executes on this computer     /     Public rubric v1")

    def build_ui(self):
        shell = QWidget()
        layout = QHBoxLayout(shell)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setCentralWidget(shell)
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(12, 16, 12, 12)
        side.setSpacing(9)
        side.addWidget(label("KAIROS", "brand"))
        side.addWidget(label("2027 — JUDGING CONSOLE", "eyebrow"))
        side.addSpacing(12)
        self.add_button = button("+   New submission", self.new_submission, True)
        self.add_button.setObjectName("primary")
        side.addWidget(self.add_button)
        self.search = line("Search projects…")
        self.search.textChanged.connect(self.filter_submissions)
        side.addWidget(self.search)
        side.addSpacing(10)
        side.addWidget(label("PROJECT EXPLORER", "eyebrow"))
        self.project_list = QListWidget()
        self.project_list.setObjectName("projectList")
        self.project_list.currentItemChanged.connect(self.select_submission)
        side.addWidget(self.project_list, 1)
        side.addWidget(button("Practice with sample project", self.load_sample))
        side.addWidget(button("Compare evaluations", self.compare))
        side.addWidget(button("Human team assignments", self.open_team_playbook))
        side.addWidget(button("Workspace settings", self.settings))
        side.addWidget(button("Private judge review", self.integrity_review))
        side.addWidget(label("Human review and approval\nLocal evidence records", None, True))
        layout.addWidget(sidebar)
        main = QWidget()
        body = QVBoxLayout(main)
        body.setContentsMargins(16, 16, 16, 12)
        body.setSpacing(12)
        top = QHBoxLayout()
        top.addWidget(label("OFFLINE GRAND FINALE — EVALUATION DESK", "eyebrow"))
        top.addStretch()
        top.addWidget(label("HUMAN JUDGING / LOCAL", "badge"))
        body.addLayout(top)
        heading = QHBoxLayout()
        titles = QVBoxLayout()
        self.project_title = label("Judging Console", "title")
        titles.addWidget(self.project_title)
        self.project_subtitle = label("Repository inspection, witnessed evidence and judge scorecards.", "subtitle")
        self.project_subtitle.setWordWrap(True)
        titles.addWidget(self.project_subtitle)
        heading.addLayout(titles, 1)
        self.export_button = button("Export report…", self.export)
        self.export_button.setEnabled(False)
        heading.addWidget(self.export_button)
        body.addLayout(heading)
        toolbar = QHBoxLayout()
        self.checkpoint = QComboBox()
        self.checkpoint.addItems(CHECKPOINTS)
        self.checkpoint.setCurrentIndex(2)
        toolbar.addWidget(self.checkpoint)
        self.inspect_button = button("Inspect repository", self.inspect, True)
        self.inspect_button.setEnabled(False)
        toolbar.addWidget(self.inspect_button)
        self.ai_button = button("Optional AI suggestion…", self.assess_ai)
        self.ai_button.setVisible(self.store.setting("ai_suggestions_enabled", False))
        self.ai_button.setEnabled(False)
        toolbar.addWidget(self.ai_button)
        toolbar.addStretch()
        self.history_selector = QComboBox()
        self.history_selector.setMinimumWidth(160)
        self.history_selector.currentIndexChanged.connect(self.select_evaluation)
        toolbar.addWidget(self.history_selector)
        body.addLayout(toolbar)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setFixedHeight(5)
        self.progress.hide()
        body.addWidget(self.progress)
        self.stack = QStackedWidget()
        body.addWidget(self.stack, 1)
        self.build_welcome()
        self.build_workspace()
        layout.addWidget(main, 1)

    def build_welcome(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)
        hero = QFrame()
        hero.setObjectName("hero")
        content = QVBoxLayout(hero)
        content.setContentsMargins(20, 16, 20, 16)
        content.addWidget(label("GETTING STARTED", "eyebrow"))
        content.addSpacing(6)
        content.addWidget(label("KAIROS 2027 — Project evaluation", "title"))
        content.addWidget(label("1. Add a repository and select its checkpoint.\n2. Inspect source and record witnessed results.\n3. Have an authorized judge assess and approve the scorecard.", "subtitle", True))
        content.addSpacing(10)
        actions = QHBoxLayout()
        actions.addWidget(button("+   Add your first submission", self.new_submission, True))
        actions.addWidget(button("Explore practice project", self.load_sample))
        actions.addStretch()
        content.addLayout(actions)
        layout.addWidget(hero)
        row = QHBoxLayout()
        for title, value, detail in [("Public rubric", "6 criteria", "Official weighted assessment / 100"), ("Review process", "3 checkpoints", "Architecture, progress and final demo"), ("Decision authority", "Human judges", "Named reviewers verify evidence and scores")]:
            frame, _ = card(title, value, detail)
            row.addWidget(frame)
        layout.addLayout(row)
        layout.addWidget(label("THE JUDGING FRAMEWORK", "eyebrow"))
        table = QTableWidget(6, 3)
        table.setHorizontalHeaderLabels(["CRITERION", "MAXIMUM", "EVIDENCE TO LOOK FOR"])
        table.verticalHeader().hide()
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        for row_number, criterion in enumerate(CRITERIA):
            for col, value in enumerate((criterion["name"], str(criterion["maximum"]), criterion["focus"])):
                table.setItem(row_number, col, QTableWidgetItem(value))
            table.setRowHeight(row_number, 40)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(table, 1)
        layout.addWidget(label("Confidential integrity review / 100 — recorded separately by authorized judges.", "subtitle", True))
        self.stack.addWidget(page)

    def build_workspace(self):
        page = QWidget()
        body = QVBoxLayout(page)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(16)
        row = QHBoxLayout()
        self.metric_labels = []
        for title, value, detail in [("Public score", "Pending", "No automatic zero for missing evidence"), ("Source coverage", "—", "Static scan / inventory entries"), ("Evidence record", "0", "Source, witnessed and test observations")]:
            frame, metric = card(title, value, detail)
            self.metric_labels.append(metric)
            row.addWidget(frame, 1)
        body.addLayout(row)
        self.tabs = QTabWidget()
        self.tabs.setObjectName("workspaceTabs")
        body.addWidget(self.tabs, 1)
        self.overview = QTextBrowser()
        self.overview.setOpenExternalLinks(False)
        self.overview.anchorClicked.connect(self.overview_link)
        self.tabs.addTab(self.overview, "Overview")
        source = QSplitter()
        self.file_tree = QTreeWidget()
        self.file_tree.setHeaderLabels(["FROZEN SOURCE", "STATUS"])
        self.file_tree.setColumnWidth(0, 250)
        self.file_tree.currentItemChanged.connect(self.show_source)
        source.addWidget(self.file_tree)
        editor_widget = QWidget()
        editor_layout = QVBoxLayout(editor_widget)
        editor_layout.setContentsMargins(0, 0, 0, 0)
        self.code_label = label("Select an inspected file", "subtitle")
        editor_layout.addWidget(self.code_label)
        self.code = QPlainTextEdit()
        self.code.setReadOnly(True)
        self.code.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.code.setStyleSheet("QPlainTextEdit { background: #ffffff; color: #111111; border: 1px solid #888; font: 12px 'Consolas', monospace; padding: 10px; selection-background-color: #c5d9ef; selection-color: #111; }")
        self.highlighter = CodeHighlighter(self.code.document())
        editor_layout.addWidget(self.code, 1)
        source.addWidget(editor_widget)
        source.setSizes([340, 650])
        self.tabs.addTab(source, "Source explorer")
        evidence_page = QWidget()
        evidence_layout = QVBoxLayout(evidence_page)
        actions = QHBoxLayout()
        actions.addWidget(label("An observation is useful even when a workflow fails.", "subtitle"))
        actions.addStretch()
        self.evidence_button = button("+ Record evidence", self.add_evidence, True)
        actions.addWidget(self.evidence_button)
        evidence_layout.addLayout(actions)
        evidence_split = QSplitter(Qt.Orientation.Vertical)
        self.evidence_table = QTableWidget(0, 4)
        self.evidence_table.setHorizontalHeaderLabels(["EVIDENCE ID", "TYPE", "VERIFICATION", "SOURCE / OBSERVATION"])
        self.evidence_table.verticalHeader().hide()
        self.evidence_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.evidence_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.evidence_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.evidence_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.evidence_table.itemSelectionChanged.connect(self.show_evidence)
        evidence_split.addWidget(self.evidence_table)
        self.evidence_detail = QTextBrowser()
        evidence_split.addWidget(self.evidence_detail)
        evidence_split.setSizes([300, 180])
        evidence_layout.addWidget(evidence_split, 1)
        self.tabs.addTab(evidence_page, "Evidence ledger")
        score_page = QWidget()
        score_layout = QVBoxLayout(score_page)
        self.score_notice = label("PROVISIONAL / Human review required", "badge")
        score_layout.addWidget(self.score_notice)
        self.score_table = QTableWidget(6, 4)
        self.score_table.setHorizontalHeaderLabels(["CRITERION", "SCORE", "MAX", "RATIONALE & EVIDENCE"])
        self.score_table.verticalHeader().hide()
        self.score_table.setWordWrap(True)
        self.score_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.score_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.score_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.score_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.score_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        score_layout.addWidget(self.score_table, 1)
        self.judge_button = button("Review / approve published score", self.judge_scores, True)
        score_layout.addWidget(self.judge_button)
        self.tabs.addTab(score_page, "Scoring & review")
        self.history = QTextBrowser()
        self.tabs.addTab(self.history, "Evaluation history")
        self.stack.addWidget(page)

    def refresh_submissions(self, select_id=None):
        self.project_list.blockSignals(True)
        self.project_list.clear()
        for submission in self.store.submissions():
            item = QListWidgetItem(f"{submission['title']}\n{submission['kind']}  ·  {submission['id'][-6:].upper()}")
            item.setData(Qt.ItemDataRole.UserRole, submission)
            item.setToolTip(submission["source"])
            self.project_list.addItem(item)
        self.project_list.blockSignals(False)
        if select_id:
            for i in range(self.project_list.count()):
                item = self.project_list.item(i)
                if item.data(Qt.ItemDataRole.UserRole)["id"] == select_id:
                    self.project_list.setCurrentItem(item)
                    break
        elif self.project_list.count():
            self.project_list.setCurrentRow(0)
        self.filter_submissions(self.search.text())

    def filter_submissions(self, text):
        for i in range(self.project_list.count()):
            item = self.project_list.item(i)
            item.setHidden(text.casefold() not in item.text().casefold())

    def new_submission(self):
        if self.busy:
            return
        dialog = SubmissionDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                item = self.store.add_submission(dialog.data())
                self.refresh_submissions(item["id"])
            except ValueError as exc:
                self.error(str(exc))

    def load_sample(self):
        if self.busy:
            return
        for item in self.store.submissions():
            if item.get("sample"):
                self.refresh_submissions(item["id"])
                return
        example = Path(__file__).resolve().parent.parent / "examples" / "campus_queue"
        item = self.store.add_submission({"title": "Campus Queue · practice", "team": "Synthetic practice submission", "kind": "Software", "track": "Practice only", "sample": True,
            "source": str(example), "ref": "", "problem": "Practice fixture: reduce waiting at a campus service desk through a small ticket queue API. No real user study or competition performance is claimed."})
        self.refresh_submissions(item["id"])
        self.inspect()

    def select_submission(self, current, previous=None):
        if not current:
            return
        self.current_submission = current.data(Qt.ItemDataRole.UserRole)
        self.project_title.setText(self.current_submission["title"])
        self.project_subtitle.setText(f"{self.current_submission['kind']}  /  {self.current_submission['track'] or 'Track not assigned'}  /  {self.current_submission['id']}")
        self.inspect_button.setEnabled(not self.busy)
        self.refresh_evaluations()

    def refresh_evaluations(self, select_id=None):
        if not self.current_submission:
            return
        evaluations = self.store.evaluations(self.current_submission["id"])
        self.history_selector.blockSignals(True)
        self.history_selector.clear()
        for evaluation in evaluations:
            self.history_selector.addItem(f"{evaluation['checkpoint'].split(' · ')[0]} · {evaluation['created'][5:16]}", evaluation["id"])
        if select_id:
            index = self.history_selector.findData(select_id)
            self.history_selector.setCurrentIndex(max(0, index))
        self.history_selector.blockSignals(False)
        self.select_evaluation()

    def select_evaluation(self, *_):
        eval_id = self.history_selector.currentData()
        self.current_evaluation = self.store.evaluation(eval_id) if eval_id else None
        self.export_button.setEnabled(bool(eval_id) and not self.busy)
        if eval_id:
            self.render()
            self.stack.setCurrentIndex(1)
        else:
            self.stack.setCurrentIndex(0)
            self.ai_button.setEnabled(False)

    def set_busy(self, busy):
        self.busy = busy
        self.progress.setVisible(busy)
        self.project_list.setEnabled(not busy)
        self.add_button.setEnabled(not busy)
        self.checkpoint.setEnabled(not busy)
        self.history_selector.setEnabled(not busy)
        self.inspect_button.setEnabled(not busy and self.current_submission is not None)
        eval_id = self.current_evaluation["id"] if self.current_evaluation else None
        approved = self.store.approval(eval_id) if eval_id else None
        for widget in (self.ai_button, self.evidence_button, self.judge_button):
            widget.setEnabled(not busy and bool(eval_id) and not approved)
        self.export_button.setEnabled(not busy and bool(eval_id))

    def run_task(self, fn, done, submission_id):
        self.set_busy(True)
        self.job_id = self.store.job(submission_id)
        self.task = Task(fn)
        self.task.signals.progress.connect(self.task_progress)
        self.task.signals.result.connect(lambda result: self.task_done(result, done))
        self.task.signals.error.connect(self.task_failed)
        self.pool.start(self.task)

    def task_progress(self, message):
        self.statusBar().showMessage(message)
        if self.job_id:
            self.store.update_job(self.job_id, "running", message)

    def task_done(self, result, done):
        try:
            done(result)
            self.store.update_job(self.job_id, "completed", "Evaluation saved")
        except Exception as exc:
            self.store.update_job(self.job_id, "failed", str(exc))
            self.error(str(exc))
        finally:
            self.job_id = None
            self.set_busy(False)
            self.statusBar().showMessage("Evaluation saved locally. Review evidence before approving scores.")

    def task_failed(self, message):
        self.store.update_job(self.job_id, "failed", message)
        self.job_id = None
        self.set_busy(False)
        self.statusBar().showMessage("Evaluation attempt failed. Earlier reports are preserved.")
        self.error(message)

    def inspect(self):
        if not self.current_submission or self.busy:
            return
        submission = dict(self.current_submission)
        checkpoint = self.checkpoint.currentText()
        self.run_task(lambda progress: inspect_submission(submission, checkpoint, self.store.root, progress), self.accept_evaluation, submission["id"])

    def accept_evaluation(self, result):
        self.store.save_evaluation(result)
        self.refresh_evaluations(result["id"])

    def assess_ai(self):
        if self.busy or not self.current_evaluation:
            return
        if not self.store.setting("ai_suggestions_enabled", False):
            return
        if not self.store.setting("cloud_consent", False) or not self.store.setting("model", ""):
            self.settings()
            if not self.store.setting("cloud_consent", False) or not self.store.setting("model", ""):
                return
        bundle, coverage = evidence_bundle(self.current_evaluation)
        answer = QMessageBox.question(self, "Send evaluation evidence to AI?",
            f"Send {coverage['included_evidence']} of {coverage['available_evidence']} evidence items ({coverage['characters']:,} characters) to OpenAI for two assessment calls?\n\nSource excerpts and observations can contain private information. Review the Evidence ledger first. API charges may apply. Attached files are not sent.")
        if answer != QMessageBox.StandardButton.Yes:
            return
        evaluation = copy.deepcopy(self.current_evaluation)
        model = self.store.setting("model")
        project_type = self.current_submission["kind"]
        self.run_task(lambda progress: score_evaluation(evaluation, project_type, model, self.session_key, progress), self.accept_evaluation, evaluation["submission_id"])

    def render(self):
        evaluation = self.current_evaluation
        approval = self.store.approval(evaluation["id"])
        scores = approval["scores"] if approval else evaluation["scores"]
        total = score_total(scores)
        counts = evaluation["summary"]["file_counts"]
        scanned = counts.get("static_scanned", 0)
        self.metric_labels[0].setText(f"{total:g} / 100" if total is not None else "Pending")
        self.metric_labels[1].setText(f"{scanned} / {len(evaluation['snapshot']['manifest'])}")
        self.metric_labels[2].setText(str(len(evaluation["evidence"])))
        self.render_overview(approval)
        self.file_tree.clear()
        self.code.clear()
        self.code_label.setText("Select an inspected file · frozen, redacted source · read only")
        for item in evaluation["snapshot"]["manifest"]:
            tree_item = QTreeWidgetItem([item["path"], item["status"].replace("_", " ")])
            tree_item.setData(0, Qt.ItemDataRole.UserRole, item)
            tree_item.setToolTip(0, item.get("reason", ""))
            self.file_tree.addTopLevelItem(tree_item)
        self.evidence_table.setRowCount(len(evaluation["evidence"]))
        for i, evidence in enumerate(evaluation["evidence"]):
            values = (evidence["id"], evidence["kind"], evidence["status"], evidence.get("path", evidence["text"][:100]))
            for col, value in enumerate(values):
                self.evidence_table.setItem(i, col, QTableWidgetItem(value))
        if evaluation["evidence"]:
            self.evidence_table.selectRow(0)
        for row, criterion in enumerate(CRITERIA):
            score = next(s for s in scores if s["criterion"] == criterion["id"])
            values = (criterion["name"], str(score["score"]) if score["score"] is not None else "Pending", str(criterion["maximum"]), score["reason"] + "\n" + ", ".join(score["evidence_ids"]))
            for col, value in enumerate(values):
                self.score_table.setItem(row, col, QTableWidgetItem(value))
            self.score_table.setRowHeight(row, 72)
        self.score_notice.setText("JUDGE APPROVED / Published demonstration score" if approval else evaluation["status"].upper())
        self.render_history()
        self.set_busy(self.busy)

    def render_overview(self, approval):
        e = self.current_evaluation
        esc = html.escape
        findings = "".join(f"<li><b>{esc(f['path'])}:{f['line']}</b> — {esc(f['text'])}</li>" for f in e["findings"])
        ai = ""
        if e["ai_runs"]:
            run = e["ai_runs"][-1]
            ai = f"<h3>Latest AI assessment</h3><p>{esc(run['passes'][0]['assessment']['summary'])}</p><p>Evidence supplied: {run['coverage']['included_evidence']} / {run['coverage']['available_evidence']} items. Two passes; human review required.</p>"
            for number, assessment in enumerate(run["passes"], 1):
                ai += f"<h4>Pass {number} · {esc(assessment['model'])}</h4><p>" + esc(assessment["assessment"]["summary"]) + "</p><ul>"
                ai += "".join(f"<li>{esc(BY_ID[s['criterion']]['name'])}: {s['score'] if s['score'] is not None else 'Pending'} — {esc(s['reason'])}</li>" for s in assessment["assessment"]["scores"]) + "</ul>"
                ai += "<p>Questions for judges:</p><ul>" + "".join(f"<li>{esc(q)}</li>" for q in assessment["assessment"]["questions"]) + "</ul>"
        disagreement = ""
        if e["disagreements"]:
            disagreement = "<p style='color:#9a5c2e'><b>Review AI disagreement:</b> " + esc(", ".join(BY_ID[c]["name"] for c in e["disagreements"])) + "</p>"
        self.overview.setHtml(f"""<style>body{{font-family:'Segoe UI';color:#294136;font-size:13px}}h2{{font-size:22px}}h3{{margin-top:24px}}p,li{{line-height:1.6}}code{{color:#55734a}}</style>
<p style='color:#77906a;letter-spacing:2px'>EVALUATION SNAPSHOT</p><h2>{esc(e['checkpoint'])}</h2>
<p><b>Status:</b> {'Judge approved' if approval else esc(e['status'])}<br><b>Created:</b> {esc(e['created'])}<br><b>Frozen source:</b> <code>{esc(e['snapshot']['commit'])}</code></p>
<p>{esc(e['snapshot']['origin'])}</p><h3>What was verified</h3><p>{esc(e['summary']['coverage_note'])}</p>
<p><b>Runtime:</b> {esc(e['summary']['execution'])}</p><h3>Inspection notes</h3><ul>{findings or '<li>No findings from the limited structural checks. This is not a clean bill of health.</li>'}</ul>
<h3>Next steps</h3><ol><li>Inspect frozen source and record corroborated problem/impact evidence.</li><li>Test the core workflow in a separate isolated environment; add the actual result.</li><li>Record live demonstration, hardware behavior where applicable, and judge questions.</li><li>Enter an evidence-backed judge assessment and have an authorized judge approve it.</li></ol>
{disagreement}{ai}<p>Official rubric: <a href='rules'>kairos2027.in/rules</a> · Confidential integrity remains a private human review.</p>""")

    def overview_link(self, url):
        if url.toString() == "rules":
            QMessageBox.information(self, "Official rubric source", RULES_URL + "\n\nRubric snapshot: December 19, 2026. Confirm organizer changes before competition use.")

    def show_source(self, current, previous=None):
        if not current or not self.current_evaluation:
            return
        item = current.data(0, Qt.ItemDataRole.UserRole)
        self.code_label.setText(item["path"] + "  ·  " + item["status"].replace("_", " "))
        if item["status"] != "static_scanned":
            self.code.setPlainText("Not included in this snapshot.\n\n" + item.get("reason", "Unsupported content"))
            return
        root = Path(self.current_evaluation["snapshot"]["root"]).resolve()
        path = (root / item["path"]).resolve()
        if not path.is_relative_to(root):
            self.code.setPlainText("Unsafe source path rejected.")
            return
        try:
            text = path.read_text(encoding="utf-8")
            self.code.setPlainText("\n".join(f"{i:4}   {line}" for i, line in enumerate(text.splitlines(), 1)))
        except OSError:
            self.code.setPlainText("Snapshot file is unavailable. Restore it or create a new evaluation.")

    def show_evidence(self):
        if not self.current_evaluation:
            return
        row = self.evidence_table.currentRow()
        if row < 0 or row >= len(self.current_evaluation["evidence"]):
            return
        evidence = self.current_evaluation["evidence"][row]
        esc = html.escape
        citation = f"{evidence.get('path', 'Observation')} : {evidence.get('start_line', '')}–{evidence.get('end_line', '')}"
        self.evidence_detail.setHtml(f"<h3>{esc(evidence['id'])} · {esc(evidence['kind'])}</h3><p>{esc(citation)} · {esc(evidence['status'])}</p><p>{esc(evidence.get('note', ''))}</p><p>{esc(' '.join(evidence.get('facts', [])))}</p><pre style='white-space:pre-wrap'>{esc(evidence['text'])}</pre>")

    def add_evidence(self):
        if not self.current_evaluation or self.busy:
            return
        if self.store.approval(self.current_evaluation["id"]):
            return
        evaluation = copy.deepcopy(self.current_evaluation)
        dialog = ObservationDialog(evaluation, self.store.root, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                self.store.save_evaluation(evaluation)
                self.current_evaluation = evaluation
                self.render()
            except ValueError as exc:
                self.error(str(exc))

    def judge_scores(self):
        if not self.current_evaluation or self.busy:
            return
        if self.store.approval(self.current_evaluation["id"]):
            return
        if not self.store.setting("judge_credential"):
            self.settings()
            if not self.store.setting("judge_credential"):
                return
        dialog = JudgeDialog(self.store, copy.deepcopy(self.current_evaluation), self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.current_evaluation = self.store.evaluation(self.current_evaluation["id"])
            self.render()

    def settings(self):
        if self.busy:
            return
        dialog = SettingsDialog(self.store, self.session_key, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            enabled = self.store.setting("ai_suggestions_enabled", False)
            self.session_key = dialog.key.text() if enabled else ""
            self.ai_button.setVisible(enabled)

    def build_menus(self):
        file_menu = self.menuBar().addMenu("&File")
        file_menu.addAction("&New submission…", self.new_submission, "Ctrl+N")
        file_menu.addAction("&Export report…", self.export, "Ctrl+E")
        file_menu.addSeparator()
        file_menu.addAction("E&xit", self.close, "Alt+F4")
        review_menu = self.menuBar().addMenu("&Review")
        review_menu.addAction("Inspect repository", self.inspect, "F5")
        review_menu.addAction("Record evidence…", self.add_evidence, "Ctrl+R")
        review_menu.addAction("Judge scorecard…", self.judge_scores)
        review_menu.addAction("Compare evaluations…", self.compare)
        tools = self.menuBar().addMenu("&Tools")
        tools.addAction("Workspace settings…", self.settings)
        tools.addAction("Private judge review…", self.integrity_review)
        help_menu = self.menuBar().addMenu("&Help")
        help_menu.addAction("Human team assignments", self.open_team_playbook)
        help_menu.addAction("About", lambda: QMessageBox.information(self, "KAIROS Judging Console", "KAIROS 2027\nHuman-led repository evaluation and judging.\nAI suggestions are optional and disabled by default."))

    def open_team_playbook(self):
        path = Path(__file__).resolve().parents[1] / "docs" / "HUMAN_TEAM_PLAYBOOK.md"
        if not path.exists():
            self.error("The team playbook was not found in this checkout's docs folder.")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Human team assignments — KAIROS 2027")
        dialog.resize(1050, 760)
        layout = QVBoxLayout(dialog)
        viewer = QTextBrowser()
        viewer.setOpenExternalLinks(False)
        viewer.setMarkdown(path.read_text(encoding="utf-8"))
        layout.addWidget(viewer, 1)
        layout.addWidget(label("Editable roster: docs/team_assignments.csv   |   Evidence and handoff forms: docs/templates", "subtitle", True))
        close = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        close.rejected.connect(dialog.reject)
        layout.addWidget(close)
        dialog.exec()

    def compare(self):
        if self.busy:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Compare evaluations · raw public scores")
        dialog.resize(1120, 650)
        layout = QVBoxLayout(dialog)
        layout.addWidget(label("Submission comparison", "sectionTitle"))
        layout.addWidget(label("Latest evaluation per submission. Pending and checkpoint scores are not final rankings. Confidential integrity scores are excluded. Panel normalization is not configured.", None, True))
        columns = ["SUBMISSION", "MODE", "CHECKPOINT", "STATUS"] + [c["name"] for c in CRITERIA] + ["PUBLIC /100"]
        submissions = self.store.submissions()
        table = QTableWidget(len(submissions), len(columns))
        table.setHorizontalHeaderLabels(columns)
        table.verticalHeader().hide()
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setWordWrap(True)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        for row, submission in enumerate(submissions):
            evaluations = self.store.evaluations(submission["id"])
            evaluation = evaluations[0] if evaluations else None
            approval = self.store.approval(evaluation["id"]) if evaluation else None
            scores = approval["scores"] if approval else evaluation["scores"] if evaluation else []
            by_id = {s["criterion"]: s for s in scores}
            total = score_total(scores) if scores else None
            values = [submission["id"], submission["kind"], evaluation["checkpoint"].split(" · ")[0] if evaluation else "—",
                      "Approved" if approval else "Provisional" if evaluation else "Not inspected"]
            values += [str(by_id[c["id"]]["score"]) if by_id.get(c["id"], {}).get("score") is not None else "Pending" for c in CRITERIA]
            values += [f"{total:g}" if total is not None else "Pending"]
            for col, value in enumerate(values):
                table.setItem(row, col, QTableWidgetItem(value))
            table.setRowHeight(row, 55)
        layout.addWidget(table, 1)
        close = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        close.rejected.connect(dialog.reject)
        layout.addWidget(close)
        dialog.exec()

    def integrity_review(self):
        if self.busy:
            return
        if not self.store.setting("judge_credential"):
            self.settings()
            if not self.store.setting("judge_credential"):
                return
        password, ok = QInputDialog.getText(self, "Private judge access", "Judge passphrase", QLineEdit.EchoMode.Password)
        if not ok:
            return
        if not self.store.authenticate(password):
            self.error("Invalid judge passphrase.")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Private judge review · not included in public exports")
        dialog.resize(800, 680)
        outer = QVBoxLayout(dialog)
        note = label("Confidential integrity / 100. Use the organizer-approved private rubric. This application does not invent criteria, automate disqualification or publish a normalized leaderboard.", None, True)
        outer.addWidget(note)
        if self.current_evaluation:
            evaluation_id = self.current_evaluation["id"]
            record = self.store.integrity(evaluation_id, password)
            form = QFormLayout()
            actor = line("Judge name", record["judge"] if record else "")
            score = QDoubleSpinBox()
            score.setRange(0, 100)
            score.setValue(record["score"] if record else 0)
            rationale = QTextEdit(record["reason"] if record else "")
            rationale.setMaximumHeight(110)
            rationale.setPlaceholderText("Required: private rubric version, evidence and rationale")
            form.addRow("Judge", actor)
            form.addRow("Integrity score", score)
            form.addRow("Private rationale", rationale)
            outer.addLayout(form)
            if record:
                outer.addWidget(label("Private integrity decision recorded separately from the public score.", "badge"))
            else:
                outer.addWidget(label("No integrity score recorded. The input below is not an awarded score.", "subtitle", True))
            save = button("Record private integrity decision", lambda: self.save_private(dialog, evaluation_id, score.value(), actor.text(), password, rationale.toPlainText()), True)
            outer.addWidget(save)
        outer.addWidget(label("PRIVATE AUDIT TRAIL", "eyebrow"))
        audit = QPlainTextEdit()
        audit.setReadOnly(True)
        audit.setPlainText("\n\n".join(f"{a['time']} · {a['actor']} · {a['action']}\n{a['target']}\n{a['detail']}" for a in self.store.audit(password)))
        outer.addWidget(audit, 1)
        close = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        close.rejected.connect(dialog.reject)
        outer.addWidget(close)
        dialog.exec()

    def save_private(self, dialog, evaluation_id, score, actor, password, rationale):
        try:
            self.store.save_integrity(evaluation_id, score, actor, password, rationale)
        except ValueError as exc:
            self.error(str(exc))
            return
        dialog.accept()
        self.statusBar().showMessage("Private integrity decision recorded. Public exports remain unchanged.")

    def render_history(self):
        evaluations = self.store.evaluations(self.current_submission["id"])
        esc = html.escape
        content = "<h2>Checkpoint & evaluation history</h2><p>Each attempt retains its own frozen source and evidence. Earlier scores are never summed into the final score.</p>"
        for e in evaluations:
            approval = self.store.approval(e["id"])
            content += f"<h3>{esc(e['checkpoint'])}</h3><p>{esc(e['created'])} · {'Approved' if approval else esc(e['status'])}<br>{esc(e['id'])}<br>{esc(e['snapshot']['commit'])}</p>"
        with self.store.connect() as db:
            jobs = db.execute("SELECT * FROM jobs WHERE submission_id=? ORDER BY created DESC", (self.current_submission["id"],)).fetchall()
        content += "<h3>Processing attempts</h3>" + "".join(f"<p>{esc(j['created'])} · {esc(j['status'])}<br>{esc(j['message'])}</p>" for j in jobs)
        self.history.setHtml(content)

    def export(self):
        if not self.current_evaluation:
            return
        path, selected = QFileDialog.getSaveFileName(self, "Export public evaluation report", f"{self.current_evaluation['id']}.html", "HTML report (*.html);;JSON data (*.json)")
        if not path:
            return
        if not Path(path).suffix:
            path += ".json" if "JSON" in selected else ".html"
        try:
            export_report(path, self.current_evaluation, self.store.approval(self.current_evaluation["id"]))
        except (OSError, ValueError) as exc:
            self.error(str(exc))
            return
        self.statusBar().showMessage(f"Public report exported: {path} · confidential records excluded")

    def error(self, message):
        QMessageBox.warning(self, "KAIROS · Action needs attention", message)

    def closeEvent(self, event: QCloseEvent):
        if self.busy:
            QMessageBox.information(self, "Evaluation in progress", "Wait for the current bounded evaluation attempt to finish before closing.")
            event.ignore()
            return
        self.session_key = ""
        event.accept()


def main():
    parser = argparse.ArgumentParser(description="KAIROS 2027 desktop evaluation workbench")
    parser.add_argument("--data-dir", default=str(Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "KairosEvaluator"))
    parser.add_argument("--screenshot", help="Render a screenshot and exit (for visual verification)")
    parser.add_argument("--sample", action="store_true", help="Load the clearly labelled practice project")
    args = parser.parse_args()
    app = QApplication(sys.argv[:1])
    app.setApplicationName("KAIROS Evaluation Workbench")
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = MainWindow(args.data_dir)
    window.show()
    if args.sample:
        QTimer.singleShot(100, window.load_sample)
    if args.screenshot:
        def capture():
            if window.busy:
                QTimer.singleShot(300, capture)
                return
            path = Path(args.screenshot)
            path.parent.mkdir(parents=True, exist_ok=True)
            window.grab().save(str(path))
            app.quit()
        QTimer.singleShot(1500, capture)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

