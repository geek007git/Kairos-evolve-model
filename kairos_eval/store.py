"""Single-workstation persistence with an explicit judge approval boundary."""

import hashlib
import hmac
import json
import math
import secrets
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .rubric import validate_scores


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def uid(prefix):
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


class Store:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.db = self.root / "workspace.sqlite3"
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS submissions (id TEXT PRIMARY KEY, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS evaluations (id TEXT PRIMARY KEY, submission_id TEXT NOT NULL, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS approvals (evaluation_id TEXT PRIMARY KEY, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS integrity (evaluation_id TEXT PRIMARY KEY, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, time TEXT, actor TEXT, action TEXT, target TEXT, detail TEXT);
                CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, submission_id TEXT, status TEXT, message TEXT, created TEXT, updated TEXT);
            """)

    def connect(self):
        db = sqlite3.connect(self.db, timeout=30)
        db.row_factory = sqlite3.Row
        return db

    def _audit(self, db, actor, action, target, detail=""):
        db.execute("INSERT INTO audit(time,actor,action,target,detail) VALUES(?,?,?,?,?)", (now(), actor, action, target, detail))

    def setting(self, key, default=None):
        with self.connect() as db:
            row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else default

    def set_setting(self, key, value):
        if key == "judge_credential":
            raise ValueError("Use the judge credential setup method.")
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, json.dumps(value)))

    def setup_judge(self, password):
        if len(password) < 10:
            raise ValueError("Use a judge passphrase with at least 10 characters.")
        salt = secrets.token_hex(16)
        record = {"salt": salt, "hash": hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600_000).hex()}
        with self.connect() as db:
            if db.execute("SELECT 1 FROM settings WHERE key='judge_credential'").fetchone():
                raise ValueError("Judge passphrase is already configured.")
            db.execute("INSERT INTO settings VALUES(?,?)", ("judge_credential", json.dumps(record)))
            self._audit(db, "workspace owner", "judge_access_configured", "workspace")

    def authenticate(self, password):
        record = self.setting("judge_credential")
        if not record:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(record["salt"]), 600_000).hex()
        return hmac.compare_digest(actual, record["hash"])

    def require_judge(self, password, actor):
        if not actor.strip() or not self.authenticate(password):
            raise ValueError("A valid judge passphrase and judge name are required.")

    def add_submission(self, data):
        required = ("title", "source", "problem", "kind")
        if any(not str(data.get(k, "")).strip() for k in required):
            raise ValueError("Project title, source, problem statement and project type are required.")
        item = {**data, "id": uid("sub"), "created": now()}
        with self.connect() as db:
            db.execute("INSERT INTO submissions VALUES(?,?)", (item["id"], json.dumps(item)))
            self._audit(db, "operator", "submission_created", item["id"])
        return item

    def submissions(self):
        with self.connect() as db:
            return [json.loads(r[0]) for r in db.execute("SELECT data FROM submissions ORDER BY rowid DESC")]

    def save_evaluation(self, data):
        with self.connect() as db:
            if db.execute("SELECT 1 FROM approvals WHERE evaluation_id=?", (data["id"],)).fetchone():
                raise ValueError("Approved evaluations are frozen. Create a new evaluation for amendments.")
            db.execute("INSERT OR REPLACE INTO evaluations VALUES(?,?,?)", (data["id"], data["submission_id"], json.dumps(data)))
            self._audit(db, "operator", "evaluation_saved", data["id"], f"{len(data.get('evidence', []))} evidence items; {data.get('status', '')}")

    def evaluation(self, evaluation_id):
        with self.connect() as db:
            row = db.execute("SELECT data FROM evaluations WHERE id=?", (evaluation_id,)).fetchone()
        if not row:
            raise ValueError("Evaluation not found.")
        return json.loads(row[0])

    def evaluations(self, submission_id):
        with self.connect() as db:
            return [json.loads(r[0]) for r in db.execute("SELECT data FROM evaluations WHERE submission_id=? ORDER BY rowid DESC", (submission_id,))]

    def approval(self, evaluation_id):
        with self.connect() as db:
            row = db.execute("SELECT data FROM approvals WHERE evaluation_id=?", (evaluation_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def save_judge_draft(self, evaluation, actor, password, reason):
        self.require_judge(password, actor)
        if not reason.strip():
            raise ValueError("A rationale is required when saving judge score changes.")
        validate_scores(evaluation["scores"], evaluation["evidence"])
        self.save_evaluation(evaluation)
        with self.connect() as db:
            self._audit(db, actor, "judge_draft_saved", evaluation["id"], json.dumps({"reason": reason, "scores": evaluation["scores"]}))

    def approve(self, evaluation_id, scores, actor, password, reason, recused=False):
        self.require_judge(password, actor)
        if recused:
            raise ValueError("A recused judge cannot approve this evaluation.")
        if not reason.strip():
            raise ValueError("An approval rationale is required.")
        evaluation = self.evaluation(evaluation_id)
        validate_scores(scores, evaluation["evidence"], require_complete=True)
        record = {"scores": scores, "judge": actor.strip(), "reason": reason, "approved_at": now()}
        with self.connect() as db:
            if db.execute("SELECT 1 FROM approvals WHERE evaluation_id=?", (evaluation_id,)).fetchone():
                raise ValueError("Already approved. Start a new evaluation to revise the result.")
            db.execute("INSERT INTO approvals VALUES(?,?)", (evaluation_id, json.dumps(record)))
            self._audit(db, actor, "published_score_approved", evaluation_id, reason)
        return record

    def save_integrity(self, evaluation_id, score, actor, password, reason):
        self.require_judge(password, actor)
        self.evaluation(evaluation_id)
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score) or not 0 <= score <= 100 or not reason.strip():
            raise ValueError("A score from 0 to 100 and an integrity rationale are required.")
        record = {"score": score, "judge": actor, "reason": reason, "time": now()}
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO integrity VALUES(?,?)", (evaluation_id, json.dumps(record)))
            # Audit keeps historical private decisions even after an amendment.
            self._audit(db, actor, "integrity_score_recorded", evaluation_id, json.dumps(record))

    def integrity(self, evaluation_id, password):
        self.require_judge(password, "judge")
        with self.connect() as db:
            row = db.execute("SELECT data FROM integrity WHERE evaluation_id=?", (evaluation_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def audit(self, password):
        self.require_judge(password, "judge")
        with self.connect() as db:
            return [dict(r) for r in db.execute("SELECT * FROM audit ORDER BY id DESC")]

    def job(self, submission_id):
        job_id = uid("job")
        with self.connect() as db:
            db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?)", (job_id, submission_id, "running", "Freezing source", now(), now()))
        return job_id

    def update_job(self, job_id, status, message):
        with self.connect() as db:
            db.execute("UPDATE jobs SET status=?,message=?,updated=? WHERE id=?", (status, message, now(), job_id))

    def recover_jobs(self):
        with self.connect() as db:
            db.execute("UPDATE jobs SET status='interrupted', message='Application closed during processing; retry creates a new attempt.', updated=? WHERE status='running'", (now(),))

