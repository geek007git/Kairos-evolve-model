# KAIROS 2027 · Evaluation Workbench

A Python desktop judging workspace with a PyCharm-style project explorer, frozen
source viewer, evidence ledger and the official Kairos rubric. This is the first
working local edition, not a validated autonomous competition judge.

The interface uses a classic desktop theme: square controls, compact toolbars,
traditional menus and a light code editor. **Human judging is the default.** AI
controls are hidden unless an organizer explicitly enables optional suggestions
under Workspace settings. An API key is not needed for the normal judging workflow.

## Rules for humans and AI contributors

Read [AI_DLC.md](AI_DLC.md) for the development lifecycle and 16 numbered constraints.
[AGENTS.md](AGENTS.md) is the Codex entry point. Other coding tools can use
[the task prompt](docs/AI_TASK_PROMPT.md) to explicitly read the same instructions.

Rules map to concrete regression tests and accountable human reviewers in
[the evaluation contract](policy/evaluation_contract.json). Use the
[change request](docs/templates/change_request.md) and
[independent compliance review](docs/templates/compliance_review.md) for handoffs.
An optional [participant contract starter](docs/templates/participant_ai_dlc.md)
is separate and is not an official competition rule.

```powershell
.\.venv\Scripts\python.exe tools\check_policy.py
.\.venv\Scripts\python.exe -m pytest -q
```

The checker covers selected local invariants, not complete compliance. It cannot
guarantee AI obedience or replace human review. The included GitHub workflow is
prepared locally; publishing it and configuring required checks/independent
approvals on the actual remote are separate administrator actions.

## AI-DLC (standalone)

[`ai-dlc/`](ai-dlc/README.md) is a separate, general AI development lifecycle with an inspection
mode for finished projects. It has no dependency on this evaluator.

## Human team assignments

Open **Human team assignments** in the app or read
[the team playbook](docs/HUMAN_TEAM_PLAYBOOK.md). It divides preparation into ten
pods, each with what to investigate, actions, deliverables, acceptance checks and
independent verification. The default is 30 people; the playbook includes scaling
guidance and a separate event-day roster.

- [Editable assignment roster](docs/team_assignments.csv)
- [Evidence record template](docs/templates/review_record.csv)
- [Independent calibration scorecard](docs/templates/calibration_scores.csv)
- [Pod handoff template](docs/templates/pod_handoff.md)

## Start on Windows

Dependencies have been installed in this checkout's `.venv`.

**Double-click `Launch KAIROS.cmd`.** For a fresh checkout, run `Setup KAIROS.cmd`
first. The launch script opens the GUI without a terminal window.

In **PyCharm**, open this folder, select `.venv\Scripts\python.exe` as the project
interpreter and run `run.py`. A command-line equivalent is:

```powershell
.\.venv\Scripts\python.exe run.py
```

Source code lives in `kairos_eval/`; no web server or database service is needed.
The application uses PySide6/Qt Widgets and SQLite. Local data defaults to
`%LOCALAPPDATA%\KairosEvaluator`. Use `--data-dir PATH` for a separate workspace.

## Use it

1. Choose **Explore practice project**, or add a submission with a local folder
   or an HTTPS GitHub repository URL. The sample is clearly labelled synthetic
   and contains no invented competition scores.
2. Select a checkpoint and choose **Inspect repository**. GitHub imports resolve
   a commit before downloading its archive. Local folders are copied as working
   trees, never represented as authenticated Git commits.
3. Review **Source explorer**, **Overview**, and **Evidence ledger**. Static
   inspection never executes code, package scripts, Git hooks or submitted tests.
4. Choose **Record evidence** for witnessed workflows, isolated test results,
   live pitch/defense observations or specific source lines. Classify participant
   claims as claimed or unverified. Record failed workflows honestly too.
5. Optional only: enable **AI suggestions (advanced)** in **Workspace settings**,
   configure a model and session-only OpenAI API key, then explicitly consent to
   cloud processing. The optional suggestion button appears only after enabling it.
   Alternatively set `OPENAI_API_KEY` before launching. `GITHUB_TOKEN` supports
   authenticated GitHub imports. Neither token is stored by the application.
6. AI runs two independent assessment calls, validates references and score
   ranges, and flags major differences. Review **both** passes in Overview. This
   has not been calibrated against human judges. Agreement does not prove accuracy.
7. Configure a judge passphrase, then use **Scoring & review** to enter or amend
   evidence-backed scores. Approved evaluations are frozen; create a new attempt
   for amendments. Record confidential points through **Private judge review**.
8. Export a standalone HTML or JSON public report. HTML reports can also be
   printed to PDF through a browser. Private integrity scores and audit details
   are never included in public exports.

### Official rubric

| Category | Maximum |
| --- | ---: |
| Problem Understanding | 15 |
| Solution / Impact | 20 |
| Working Prototype | 25 |
| Innovation | 15 |
| Technical Implementation | 15 |
| Presentation & Demo | 10 |
| Published total | **100** |
| Confidential integrity | **100** |

Sources: [rules](https://www.kairos2027.in/rules),
[tracks](https://www.kairos2027.in/tracks),
[schedule](https://www.kairos2027.in/schedule), inspected December 20, 2026.
The code uses a versioned snapshot of the published rubric. Confirm changes
with organizers before competition use. Scoring anchors are our proposed
implementation, not an additional official document.

The offline coding window is January 22, 2027 at 12:15 IST through January 24
at 12:15 IST. Current functionality **does not** establish whether code was
written within that window. It does not integrate event GitHub webhooks.

Missing evidence leaves scores **pending**, not zero. Core prototype scores need
witnessed or runtime evidence; presentation scores need presentation observations.
Hardware evidence must come from a witnessed physical demo. Public library and
cloud provider choices do not automatically earn or lose points.

## Coverage and trust boundaries

- Inventory is limited to 20,000 entries, 100 MB of bounded content and 500 KB
  per eligible text file. Generated/dependency directories are pruned and their
  contents are not enumerated. Binary/unsupported formats are excluded.
- Supported text is scanned for structural facts and divided into source chunks.
  Individual lines exceeding 5,000 characters are omitted from excerpts and counted.
  This is not a complete semantic code review or security audit.
- Each AI pass receives the same **60,000-character evidence budget**, prioritizing
  observations and distributing chunks across files. Included/omitted evidence IDs
  and source-line coverage are retained. Large repositories will need additional
  manual review; the application does not claim the model read unseen code.
- README content proves what documentation says, not that its factual claims hold.
  Source evidence cannot prove live behavior. All model-proposed scores remain
  provisional until human approval.
- Common credential patterns are redacted and known secret files excluded. This
  is best-effort, not comprehensive data-loss prevention. Inspect what you share.
- Cloud scoring sends selected text excerpts and observations to OpenAI. It does
  not send team metadata or attachments. The Responses API request sets
  `store=false`; provider retention policies still apply. API usage can incur fees.
- Submitted code is never run on the host. This edition accepts externally
  witnessed runtime evidence. Automatic execution requires a separate disposable
  VM runner and is not implemented here. Never test untrusted projects directly
  on a judge's workstation.
- GitHub archive paths and redirects are constrained; symlinks, traversal and
  Windows path collisions are rejected. Network access is limited to GitHub API,
  codeload and the fixed OpenAI endpoint. Arbitrary demo URLs are not fetched.
- Single-workstation access only: the passphrase protects in-app judge actions;
  local SQLite and artifacts are not encrypted or protected from the same OS user.
  Do not deploy this desktop edition as a multi-user service or expose its folder.

## Implemented versus remaining

**Working:** local/GitHub source snapshots, file inventory and code browsing,
structural inspection, evidence and inert attachments, checkpoint history,
optional validated dual-pass AI integration, a public-score comparison table, manual scoring, passphrase-gated
approval and integrity entry, private audit history, durable processing-attempt
records, HTML/JSON exports and startup recovery of interrupted attempts.

**Not implemented:** automatic VM execution, authenticated competition webhook
timestamps, multi-repository merging, online qualification rules, shared judge
accounts/assignment, automatic rank publication,
and approved panel normalization. Z-score ranking is intentionally unavailable
until organizers define panel/cohort policy. Scores from checkpoints are not summed.

**Not established:** live model quality, fairness, cost per submission or throughput
for 75 teams. The API integration is tested with controlled provider responses;
real model calls require credentials. Before competition use, calibrate on diverse
projects independently scored by human judges and evaluate a held-out set.

## Verify

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m kairos_eval --data-dir artifacts\preview --sample --screenshot artifacts\preview.png
```

Tests cover safe snapshots, hostile archives, redaction, false citations,
unsupported scores, required witness evidence, approval gates, private export
isolation, failed AI calls, job recovery and the real Qt inspection-to-approval
workflow. Synthetic fixture scores are never evidence of model accuracy.

