# AI-DLC

A lightweight lifecycle for building software with a coding agent, and for inspecting a project
that is already built. Standalone: it has no connection to any app, rubric, competition or evaluator.
(Working name. To rename, replace "AI-DLC" and the folder name `ai-dlc`.)

**Design goals:** very little overhead (about 5% of the time), facts captured *while* you build,
a real developer's discipline, and a record that says honestly what was verified.

## Use it

**Easiest:** unzip the ready-made kit into an empty folder, write your problem statement in `PROBLEM.md`, open the
folder in your agent and say "build this".
The agent runs `dlc next`, which gives it one step at a time. By hand:

1. Copy this folder into your project root as `ai-dlc/` and run `ai-dlc\dlc.cmd setup` (Windows) or `./ai-dlc/dlc setup`
   (macOS/Linux). It points your agent's instruction files at this folder. **Read `START_HERE.md` first.**
2. Paste a prompt from `PROMPTS.md`: **A** new project, **B** existing project (the agent inspects it and
   gives you a dossier), **C** already started, **D** close and report, **E** running late.
3. Read `.dlc/REPORT.md` (and `.dlc/DOSSIER.md` after an inspection).

Needs Python 3.9+ for the helper (`python`, `python3` or `py`; the `dlc` / `dlc.cmd` launchers find it). No other
dependencies, no network. Works for any project language and any coding agent.

**Checked so far:** helper tests on Windows with Python 3.11 and 3.13; source parses as Python 3.9; a Node.js project
(scan, `npm test` run, failing-test capture); the `.cmd` launcher on Windows and the `sh` launcher under Git Bash.
**Not checked:** macOS, native Linux, Python 3.9/3.10 at runtime.

## What's inside

| File | Purpose |
|---|---|
| `DLC.md` | The lifecycle the agent follows: Brief → Skeleton → Slices → Harden → Close, with time shares |
| `INSPECT.md` | How an agent inspects a finished folder in ~45 minutes and what the dossier contains |
| `START_HERE.md` | Two-minute team guide: install, prompts, what you do |
| `PROMPTS.md` | Copy-paste prompts |
| `EVALUATOR_KB.md` | Knowledge-base file for a model that analyses a project's records: trust levels, checks, procedure, report format |
| `tools/dlc.py` | `next`, `evaluation`, `setup`, `init`, `log`, `run`, `scan`, `report`, `check`, `bundle`. Standard library only |
| `dlc`, `dlc.cmd` | Launchers that find Python for you (macOS/Linux, Windows) |
| `tests/` | Tests for the helper |

## The helper in one minute

```
python ai-dlc/tools/dlc.py setup                                  # points your agent files here (append-only), then init
python ai-dlc/tools/dlc.py next                                   # the one step to do now; says when to wait for you
python ai-dlc/tools/dlc.py init                                   # creates .dlc/ and the brief
python ai-dlc/tools/dlc.py log decision "SQLite over Postgres: offline demo"
python ai-dlc/tools/dlc.py run -- pytest -q                       # runs YOUR command, records the real result
python ai-dlc/tools/dlc.py scan                                   # read-only inventory, finds secrets (never prints them)
python ai-dlc/tools/dlc.py report                                 # writes .dlc/REPORT.md
python ai-dlc/tools/dlc.py check                                  # validates the log and brief
python ai-dlc/tools/dlc.py evaluation                             # checks the agent's claims, writes EVALUATION.md for an evaluating model
python ai-dlc/tools/dlc.py bundle                                 # one compact .dlc/bundle.json for an analysing model
```

- `run` executes only the command you give it, in your project folder, with a timeout (default 300 s). It
  cannot hang on prompts or leftover child processes (it kills the whole process tree on timeout) and handles
  any console encoding. Results are stored as `tool_run`: real exit code, output tail, the failing lines
  (`failures_seen`) and an output hash, secrets redacted.
- `log` stores what someone *says*; it is marked `agent_reported` and never counted as verified.
- `scan` reads files only. It executes nothing, does not follow symlinks, skips dependency folders,
  never reads real `.env` files and does not call git.

## Honest limits

The helper cannot tell whether a product is good, whether a self-reported line is true, or who typed a
human's answer. A passing run shows that command passed, not that the product is correct. The secret scan
is a pattern check, not a guarantee. The report is a faithful summary of its records, nothing more.
