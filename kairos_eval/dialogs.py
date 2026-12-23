import hashlib
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox,
    QFileDialog, QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QPushButton, QSpinBox, QTabWidget, QTextEdit, QVBoxLayout, QWidget)

from .engine import add_observation
from .rubric import BY_ID, CRITERIA, validate_scores
from .store import uid


def line(placeholder="", text=""):
    edit = QLineEdit(text)
    edit.setPlaceholderText(placeholder)
    return edit


def buttons(dialog):
    box = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
    box.accepted.connect(dialog.accept)
    box.rejected.connect(dialog.reject)
    return box


class SubmissionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New submission · KAIROS")
        self.resize(640, 610)
        outer = QVBoxLayout(self)
        header = QLabel("Add a project to the judging workspace")
        header.setObjectName("sectionTitle")
        outer.addWidget(header)
        note = QLabel("Local folders are copied as working-tree snapshots. GitHub imports freeze an exact commit. No submitted code runs on this computer.")
        note.setWordWrap(True)
        outer.addWidget(note)
        form = QFormLayout()
        self.title = line("e.g. Offline crop disease assistant")
        self.title.setObjectName("submissionTitle")
        self.team = line("Optional private team identifier")
        self.kind = QComboBox()
        self.kind.addItems(["Software", "Hardware", "Hybrid"])
        self.track = line("Track/problem ID; leave empty until announced")
        self.source = line("https://github.com/owner/repo or a local folder")
        self.source.setObjectName("submissionSource")
        browse = QPushButton("Browse…")
        browse.clicked.connect(self.browse)
        row = QHBoxLayout()
        row.addWidget(self.source, 1)
        row.addWidget(browse)
        self.ref = line("Commit SHA or branch", "main")
        self.problem = QTextEdit()
        self.problem.setPlaceholderText("Who is the project for? What problem and measurable outcomes does it address? This starts as a participant claim.")
        self.problem.setMinimumHeight(120)
        form.addRow("Project", self.title)
        form.addRow("Team (private)", self.team)
        form.addRow("Build mode", self.kind)
        form.addRow("Track", self.track)
        form.addRow("Repository", row)
        form.addRow("GitHub ref", self.ref)
        form.addRow("Problem statement", self.problem)
        outer.addLayout(form)
        outer.addStretch()
        outer.addWidget(buttons(self))

    def browse(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose source repository")
        if folder:
            self.source.setText(folder)

    def data(self):
        return {"title": self.title.text().strip(), "team": self.team.text().strip(), "kind": self.kind.currentText(),
                "track": self.track.text().strip(), "source": self.source.text().strip(), "ref": self.ref.text().strip(),
                "problem": self.problem.toPlainText().strip()}

    def accept(self):
        if not all(self.data()[k] for k in ("title", "source", "problem")):
            QMessageBox.warning(self, "Missing information", "Enter a project title, repository and problem statement.")
            return
        super().accept()


class ObservationDialog(QDialog):
    def __init__(self, evaluation, root, parent=None):
        super().__init__(parent)
        self.evaluation, self.root = evaluation, Path(root)
        self.setWindowTitle("Record evidence · KAIROS")
        self.resize(700, 730)
        outer = QVBoxLayout(self)
        form = QFormLayout()
        self.kind = QComboBox()
        for label, value in [("Witnessed workflow / physical prototype", "witness"), ("External isolated test result", "runtime"), ("Observed pitch / demo defense", "presentation"), ("Source inspection", "source"), ("Participant claim", "claim")]:
            self.kind.addItem(label, value)
        self.status = QComboBox()
        self.status.addItems(["observed", "claimed", "unverified"])
        self.actor = line("Name of the person who observed or supplied the evidence")
        self.text = QTextEdit()
        self.text.setPlaceholderText("Record the exact task, steps, expected vs actual result, environment and limitations. A failed test is still observed evidence; explain the failure.")
        self.text.setMinimumHeight(140)
        self.categories = []
        category_widget = QWidget()
        categories_layout = QVBoxLayout(category_widget)
        categories_layout.setContentsMargins(0, 0, 0, 0)
        for criterion in CRITERIA:
            check = QCheckBox(criterion["name"])
            self.categories.append((criterion["id"], check))
            categories_layout.addWidget(check)
        self.path = QComboBox()
        self.path.addItem("No source citation", "")
        for item in evaluation["snapshot"]["manifest"]:
            if item["status"] == "static_scanned":
                self.path.addItem(item["path"], item["path"])
        self.start = QSpinBox()
        self.end = QSpinBox()
        for spin in (self.start, self.end):
            spin.setRange(1, 1_000_000)
        ranges = QHBoxLayout()
        ranges.addWidget(self.start)
        ranges.addWidget(QLabel("through"))
        ranges.addWidget(self.end)
        self.attachment = ""
        self.attach_button = QPushButton("Attach log, screenshot or document…")
        self.attach_button.clicked.connect(self.attach)
        form.addRow("Evidence type", self.kind)
        form.addRow("Verification status", self.status)
        form.addRow("Observer", self.actor)
        form.addRow("Supports categories", category_widget)
        form.addRow("Observation", self.text)
        form.addRow("Frozen file", self.path)
        form.addRow("Line range", ranges)
        form.addRow("Supporting artifact", self.attach_button)
        outer.addLayout(form)
        note = QLabel("Test evidence is recorded from an external isolated environment. The app does not claim to have run those tests. Attached files are kept locally as supporting artifacts and are not executed.")
        note.setWordWrap(True)
        outer.addWidget(note)
        outer.addWidget(buttons(self))
        self.kind.currentIndexChanged.connect(self.kind_changed)

    def kind_changed(self):
        if self.kind.currentData() == "claim":
            self.status.setCurrentText("claimed")
            self.status.setEnabled(False)
        else:
            self.status.setEnabled(True)
            if self.status.currentText() == "claimed":
                self.status.setCurrentText("observed")

    def attach(self):
        name, _ = QFileDialog.getOpenFileName(self, "Attach supporting artifact", "", "Evidence (*.txt *.log *.json *.png *.jpg *.jpeg *.pdf)")
        if name:
            self.attachment = name
            self.attach_button.setText(Path(name).name)

    def accept(self):
        try:
            raw = None
            if self.attachment:
                path = Path(self.attachment)
                if path.stat().st_size > 5_000_000:
                    raise ValueError("Attachments are limited to 5 MB.")
                raw = path.read_bytes()
            item = add_observation(self.evaluation, kind=self.kind.currentData(),
                                   categories=[cid for cid, check in self.categories if check.isChecked()],
                                   text=self.text.toPlainText(), actor=self.actor.text(), status=self.status.currentText(),
                                   path=self.path.currentData(), start_line=self.start.value(), end_line=self.end.value())
            if raw is not None:
                folder = self.root / "attachments"
                folder.mkdir(exist_ok=True)
                artifact_id = uid("artifact") + Path(self.attachment).suffix.lower()
                (folder / artifact_id).write_bytes(raw)
                item["attachment"] = {"id": artifact_id, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self, "Evidence not saved", str(exc))
            return
        super().accept()


class JudgeDialog(QDialog):
    def __init__(self, store, evaluation, parent=None):
        super().__init__(parent)
        self.store, self.evaluation = store, evaluation
        self.setWindowTitle("Judge assessment · KAIROS")
        self.resize(850, 760)
        outer = QVBoxLayout(self)
        note = QLabel("Approve only after verifying the evidence. Scores need an anchor, a reason and relevant observed evidence. Pending categories cannot be approved.")
        note.setWordWrap(True)
        outer.addWidget(note)
        if evaluation["disagreements"]:
            warning = QLabel("AI disagreement requires your review: " + ", ".join(BY_ID[x]["name"] for x in evaluation["disagreements"]))
            warning.setWordWrap(True)
            outer.addWidget(warning)
        self.tabs = QTabWidget()
        self.tabs.setTabPosition(QTabWidget.TabPosition.West)
        self.fields = []
        by_id = {s["criterion"]: s for s in evaluation["scores"]}
        for criterion in CRITERIA:
            current = by_id[criterion["id"]]
            page = QWidget()
            layout = QVBoxLayout(page)
            title = QLabel(criterion["name"] + f" / {criterion['maximum']}")
            title.setObjectName("sectionTitle")
            layout.addWidget(title)
            focus = QLabel(criterion["focus"])
            focus.setWordWrap(True)
            layout.addWidget(focus)
            pending = QCheckBox("Pending — evidence is insufficient")
            pending.setChecked(current["score"] is None)
            layout.addWidget(pending)
            spin = QDoubleSpinBox()
            spin.setRange(0, criterion["maximum"])
            spin.setSingleStep(.5)
            spin.setDecimals(1)
            spin.setValue(current["score"] or 0)
            layout.addWidget(spin)
            anchor = QComboBox()
            for i, text in enumerate(criterion["anchors"]):
                anchor.addItem(f"{i * 25}% · {text}", i)
            anchor.setCurrentIndex(current.get("anchor") or 0)
            layout.addWidget(anchor)
            reason = QTextEdit(current["reason"])
            reason.setMinimumHeight(100)
            layout.addWidget(reason)
            layout.addWidget(QLabel("Select the observed evidence supporting this category:"))
            refs = QListWidget()
            refs.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
            for evidence in evaluation["evidence"]:
                if evidence["status"] == "observed" and criterion["id"] in evidence["categories"]:
                    item = QListWidgetItem(f"{evidence['id']} · {evidence['kind']} · {evidence.get('path', evidence['text'][:80])}")
                    item.setData(Qt.ItemDataRole.UserRole, evidence["id"])
                    item.setToolTip(evidence["text"][:2000])
                    refs.addItem(item)
                    item.setSelected(evidence["id"] in current["evidence_ids"])
            layout.addWidget(refs, 1)
            self.fields.append((criterion["id"], pending, spin, anchor, reason, refs))
            self.tabs.addTab(page, criterion["name"].split(" / ")[0])
        outer.addWidget(self.tabs, 1)
        form = QFormLayout()
        self.actor = line("Judge's full name")
        self.password = line("Workspace judge passphrase")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.reason = line("Overall approval or revision rationale")
        self.recusal = QCheckBox("I have a conflict of interest and must recuse")
        form.addRow("Judge", self.actor)
        form.addRow("Passphrase", self.password)
        form.addRow("Decision rationale", self.reason)
        form.addRow("Conflict check", self.recusal)
        outer.addLayout(form)
        row = QHBoxLayout()
        draft = QPushButton("Save judge draft")
        approve = QPushButton("Approve published score")
        approve.setObjectName("primary")
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        draft.clicked.connect(lambda: self.save(False))
        approve.clicked.connect(lambda: self.save(True))
        row.addWidget(cancel)
        row.addStretch()
        row.addWidget(draft)
        row.addWidget(approve)
        outer.addLayout(row)

    def scores(self):
        return [{"criterion": cid, "score": None if pending.isChecked() else spin.value(),
                 "anchor": None if pending.isChecked() else anchor.currentData(), "reason": reason.toPlainText(),
                 "evidence_ids": [i.data(Qt.ItemDataRole.UserRole) for i in refs.selectedItems()]}
                for cid, pending, spin, anchor, reason, refs in self.fields]

    def save(self, approve):
        try:
            self.store.require_judge(self.password.text(), self.actor.text())
            if self.recusal.isChecked():
                raise ValueError("A recused judge cannot assess this submission. Ask an independent judge.")
            scores = self.scores()
            validate_scores(scores, self.evaluation["evidence"], require_complete=approve)
            if approve:
                self.store.approve(self.evaluation["id"], scores, self.actor.text(), self.password.text(), self.reason.text())
            else:
                self.evaluation["scores"] = scores
                self.evaluation["status"] = "Judge draft · not approved"
                self.store.save_judge_draft(self.evaluation, self.actor.text(), self.password.text(), self.reason.text())
        except ValueError as exc:
            QMessageBox.warning(self, "Assessment not saved", str(exc))
            return
        super().accept()


class SettingsDialog(QDialog):
    def __init__(self, store, session_key="", parent=None):
        super().__init__(parent)
        self.store = store
        self.setWindowTitle("Workspace settings · KAIROS")
        self.resize(650, 510)
        layout = QVBoxLayout(self)
        intro = QLabel("Human judges can complete all scoring and approval without an AI model or API key.")
        intro.setWordWrap(True)
        layout.addWidget(intro)
        self.ai_enabled = QCheckBox("Enable optional AI suggestions (advanced)")
        self.ai_enabled.setChecked(store.setting("ai_suggestions_enabled", False))
        layout.addWidget(self.ai_enabled)
        self.cloud_group = QGroupBox("Optional cloud processing")
        cloud_layout = QVBoxLayout(self.cloud_group)
        form = QFormLayout()
        self.model = line("Enter an available model ID", store.setting("model", ""))
        self.key = line("Or set OPENAI_API_KEY before launch", session_key)
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self.consent = QCheckBox("Allow selected redacted source excerpts and observations to be sent to OpenAI")
        self.consent.setChecked(store.setting("cloud_consent", False))
        form.addRow("Model", self.model)
        form.addRow("API key (session only)", self.key)
        cloud_layout.addLayout(form)
        cloud_layout.addWidget(self.consent)
        note = QLabel("The key is held in memory and is not written to the workspace. API usage can incur charges. Redaction is best-effort: review source excerpts before granting consent. Attachments and team metadata are not sent. Responses request store=false; provider retention terms still apply.")
        note.setWordWrap(True)
        cloud_layout.addWidget(note)
        layout.addWidget(self.cloud_group)
        self.cloud_group.setVisible(self.ai_enabled.isChecked())
        self.ai_enabled.toggled.connect(self.cloud_group.setVisible)
        self.judge = line("Create a passphrase, at least 10 characters")
        self.judge.setEchoMode(QLineEdit.EchoMode.Password)
        if store.setting("judge_credential"):
            self.judge.setEnabled(False)
            self.judge.setPlaceholderText("Judge access configured")
        form2 = QFormLayout()
        form2.addRow("Judge access", self.judge)
        layout.addLayout(form2)
        privacy = QLabel("Single-workstation edition: the passphrase protects in-app judge actions. The database and artifacts are local files, not encrypted storage or a multi-user authorization boundary. Protect the Windows account and data folder.")
        privacy.setWordWrap(True)
        layout.addWidget(privacy)
        layout.addStretch()
        layout.addWidget(buttons(self))

    def accept(self):
        try:
            if self.judge.isEnabled() and self.judge.text():
                self.store.setup_judge(self.judge.text())
            self.store.set_setting("model", self.model.text().strip())
            self.store.set_setting("ai_suggestions_enabled", self.ai_enabled.isChecked())
            self.store.set_setting("cloud_consent", self.ai_enabled.isChecked() and self.consent.isChecked())
        except ValueError as exc:
            QMessageBox.warning(self, "Settings not saved", str(exc))
            return
        super().accept()

