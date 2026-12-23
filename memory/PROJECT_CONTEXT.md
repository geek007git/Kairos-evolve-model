# Project context

**KAIROS 2027 Evaluation Workbench** — a local Python desktop app (PySide6/Qt Widgets
+ SQLite) for human judges to inspect hackathon submissions, record evidence and
score against the official six-criterion Kairos rubric. First working local edition,
not a validated autonomous judge.

## Key facts
- Human judging is the default; classic desktop theme. Optional AI suggestions are
  hidden until an organizer enables them and consent is given; keys are session-only.
- Static inspection only: submitted code, hooks, scripts and tests are never executed
  on the judge workstation.
- Local data: `%LOCALAPPDATA%\KairosEvaluator` (override with `--data-dir PATH`).
- Platform of the owner: Windows 11, PowerShell. Not a git repository (as of 2026-12-23).

## Layout
| Path | Purpose |
|---|---|
| `kairos_eval/` | App source: `app.py` (GUI), `engine.py`, `rubric.py`, `store.py` (SQLite), `snapshot.py`, `analysis.py`, `reports.py`, `ai.py`, `network.py`, `dialogs.py`, `theme.py` |
| `tests/` | pytest suite (analysis, desktop, evaluation, policy, snapshot) |
| `tools/check_policy.py` | Non-executing policy invariant checker |
| `policy/evaluation_contract.json` | Machine-readable rules KAI-001..016 |
| `AGENTS.md`, `AI_DLC.md` | Contributor rules and lifecycle |
| `docs/` | Task prompt, file-only evaluator plan (proposal), team playbook/assignments, templates, review records |
| `examples/` | Synthetic practice project |
| `run.py`, `Launch KAIROS.cmd`, `Setup KAIROS.cmd` | Launchers |

## Commands (Windows, from repo root)
```powershell
.\.venv\Scripts\python.exe tools\check_policy.py
.\.venv\Scripts\python.exe -m pytest -q          # CI uses QT_QPA_PLATFORM=offscreen
.\.venv\Scripts\python.exe run.py                # launch the GUI
```

## Glossary
- **Evidence ledger**: recorded observations tied to exact source references.
- **Pending**: category with no real relevant observed evidence; never defaulted to a score.
- **Frozen/approved evaluation**: immutable; revisions create a new evaluation record.
