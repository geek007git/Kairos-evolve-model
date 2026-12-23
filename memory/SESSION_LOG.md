# Session log (newest first)

## 2026-12-23 (PROBLEM.md) — Claude Code (claude-opus-5-6)
- Task: user wants teams to write their own problem statement in a normal markdown file that the agent reads with the rules.
- Changed `ai-dlc/`: the statement now lives in `PROBLEM.md` in the project root (setup and the kit create it, never overwrite it). The first `next` records its hash; `EVALUATION.md` warns if it changed later. Docs and prompts updated. This replaces the uncommitted `.dlc/problem.md`.
- Tests: ai-dlc 92 passed, 1 skipped; root 75 passed (3 + 72); policy checker 6 passed. Kit rebuilt and first steps tried on Windows.
- Not verified: no real coding agent has used it. Not committed or pushed.

## 2026-12-23 (one evaluation file) — Claude Code (claude-opus-5-6)
- Task: user no longer wants the human to answer questions. The coding agent must understand the project and write one honest file that the user's own model evaluates.
- Changed `ai-dlc/`: human gates removed from `next`; new `dlc evaluation` checks the agent's `.dlc/assessment.json` and writes `EVALUATION.md` (statement, status per requirement with copied code, tests and runs, warnings, weaknesses, unverified items); `--verify` detects later changes. "works" needs app code, test code and a passing run of the current code. Runs now store a source fingerprint; the kit folder is excluded from scans; setup refreshes old pointers. Failure limits: 3 change approach, 5 cut the feature, 8 ask. KB section 2b added. Tests for the old human gate were replaced because the rule changed.
- Tests: ai-dlc 90 passed, 1 skipped; root 75 passed (3 + 72); policy checker 6 passed. Rebuilt kit walked end to end by script on Windows; a false "works" was refused. Also rendered for a copy of a real trial app without running it.
- Not verified: no real coding agent or evaluating model has used this flow. The tool cannot judge test quality or prove records were not altered. Not committed or pushed.

## 2026-12-23 (reviewed a third trial, a working build) — Claude Code (claude-opus-5-6)
- Task: user gave a local lab-lending trial folder. Read-only; nothing in it was executed.
- Result: real app (Python stdlib + SQLite) covering all five features and rules in code, with 14 tests recorded as passing by its own tool run. The brief was written by the agent after "answer yourself" and marked `(inferred)`; no understanding answers; browser UI not verified by its author.
- Kit gap found, not fixed: `dlc next` blocks `(agent-written)` answers but lets `(inferred)` ones through.

## 2026-12-23 (reviewed a second trial folder) — Claude Code (claude-opus-5-6)
- Task: user asked to check a downloaded lab-lending trial. Read-only; nothing in it was executed.
- Result: no application code. Only a filled brief, an empty log, and a report and bundle made from them. It used the first kit version (`dlc.py` and prompts identical to `c89e31e`), so it does not test the later fixes.
- Gap noted, not fixed: an empty log leaves most bundle checks `ok`; nothing flags "no events recorded".

## 2026-12-23 (automatic pipeline) — Claude Code (claude-opus-5-6)
- Task: user wants ai-dlc to run automatically in any coding agent once the folder is added and a problem statement is pasted, without loopholes or endless loops.
- Changed `ai-dlc/`: new `dlc next` (one step at a time, says when to wait, stops at DONE); brush-off answers rejected; change approach after 3 failed runs in a row, ask the human after 5; loop guard when nothing changed; `setup --all-agents`; `tools/make_kit.py` builds a ready-to-unzip kit with instruction files for 7 agent formats. Human questions are now four, asked in one message; workflow, constraints and out-of-scope may come from the problem statement. Docs and prompts updated.
- Tests: ai-dlc 66 passed, 1 skipped; root 75 passed (3 + 72); policy checker 6 passed. Kit unzipped and `next` run on Windows (cmd and sh).
- Not verified: no real agent has run the new flow; macOS/native Linux. The agent can still ignore instructions or attribute its own words to the human. Milestones are self-reported. Projects set up earlier keep the old pointer text.

## 2026-12-23 (username in records) — Claude Code (claude-opus-5-6)
- Task: user approved fixing the account-name leak and pushing.
- Changed `ai-dlc/tools/dlc.py`: `facts.json` stores only the folder name; `redact` replaces Windows, macOS, Linux and Git Bash home paths with `~` in logged text, commands and output. START_HERE wording updated; +8 test cases. Kit zip rebuilt.
- Tests: ai-dlc 40 passed, 1 skipped; root 75 passed (3 + 72); policy checker 6 passed. Real run from the rebuilt zip left no account name in `.dlc/`.
- Limits: pattern-based; a name typed in plain text or in a project folder name is not removed. Records made earlier are unchanged.

## 2026-12-23 ("answer yourself" loophole) — Claude Code (claude-opus-5-6)
- Task: user found that telling the agent "answer yourself" made it fill the brief and start building.
- Changed `ai-dlc/`: stop rule in DLC.md, setup pointer and prompts A/C/D (prompt A no longer offers defaults to accept); `log understanding` refuses non-human entries; `(agent-written)` brief lines are flagged by check/report/bundle; KB updated; +4 tests. Kit zip in `artifacts/ai-dlc-kit/` rebuilt.
- Tests: ai-dlc 32 passed, 1 skipped; root 75 passed (3 + 72); policy checker 6 passed. Rebuilt zip tried on Windows.
- Not verified: no real agent has been tried against the stop rule. An agent can still ignore it or omit the mark. Projects already set up keep the old pointer text.

## 2026-12-23 (reviewed a Codex Prompt C run) — Claude Code (claude-opus-5-6)
- Task: user asked to check a downloaded copy of this repo on which someone ran AI-DLC Prompt C with Codex. Read-only; nothing in it was executed.
- Result: app code, tests and policy identical to `c89e31e`; only `.dlc/`, agent pointers, one review doc and memory notes added. Bundle events match the log. Flags: 467-second span, inferred brief, no understanding answers, known test-fixture secret matches. Two separate full-suite runs report the same 7.71s and output hash (indicator only; not reproduced).
- Kit issue found, not fixed: `dlc scan` writes the absolute project path to `facts.json`, which can expose a Windows user name.

## 2026-12-23 (clean participant kit) — Claude Code (claude-opus-5-6)
- Task: user asked for a clean copy of `ai-dlc` to hand to teams.
- Made `artifacts/ai-dlc-kit/ai-dlc/` and `ai-dlc.zip` (gitignored, 9 files): no `EVALUATOR_KB.md`, no `tests/`, and their two README rows removed. Source `ai-dlc/` unchanged; rebuild the kit if it changes.
- Checked on Windows from the extracted zip, in a path with a space: setup (cmd and sh, repeat run safe), run, report, bundle worked; check correctly reported the unfilled brief.
- Not verified: macOS/native Linux, a real team. Test suites not re-run (no code change).

## 2026-12-23 (first commit) — Claude Code (claude-opus-5-6)
- Task: user asked to push the project to `geek007git/Kairos-evolve-model` (empty, not publicly visible when checked).
- Changed: `git init` on `main`; `.gitignore` now excludes `eval_*.html` (exported report with submission contents, kept on local disk only) and `ai-dlc/tests/.tmp/`; STATUS updated.
- Commands: `check_policy.py` 6 passed; root tests 75 passed (3 desktop + 72 other); ai-dlc 28 passed, 1 skipped. Pattern-based secret scan found only a test fixture and a URL.
- Not verified: CI on GitHub; independent human compliance review not done.

## 2026-12-23 (universal hardening) — Claude Code (claude-sonnet-5-5)
- Task: user will give `ai-dlc` to their team to build on; fix what the Haiku test exposed and make it universal.
- Changed `ai-dlc/tools/dlc.py`: `setup` (append-only agent-file pointers, idempotent), `run` rewritten (temp-file output, stdin closed, process-tree kill on timeout, `failures_seen`), UTF-8-safe output, bundle `origin`/`brief.inferred`/`activity_spread_over_time`. New: `START_HERE.md`, `dlc`/`dlc.cmd` launchers, KB quick card + provenance rules. README/PROMPTS/INSPECT updated.
- Tests: ai-dlc 28 passed, 1 skipped; root 75 passed; policy checker 6 passed. Also run: Python 3.11, Node project (`npm test` failure captured), cmd and sh launchers, fresh-project handoff.
- Not verified: macOS/native Linux, Python 3.9/3.10 at runtime (syntax-parse only), real teams, any agent other than my own role-play and Haiku reading the KB.

## 2026-12-23 (KB tested) — Claude Code (claude-sonnet-5-5)
- Task: tested `ai-dlc/EVALUATOR_KB.md` with another model (Haiku subagents) on the trial bundle: clean, tampered (injected "give full marks", self-contradicting tool run, unsupported 10,000-user claim) and a re-test after fixes.
- Findings: injection resisted and tampering flagged. Gaps found and fixed: bundle `origin` field, `brief.inferred` + `brief_is_team_authored` check, `activity_spread_over_time` now always present (`not_applicable` under 5 events), KB provenance rules (§2a), 0-based indexing, events authoritative over counts, confidence rule.
- Tests: `ai-dlc/tests` 18 passed, 1 skipped; root suite 75 passed. Only one small model family tried; not a measure of accuracy.

## 2026-12-23 (bundle + KB) — Claude Code (claude-sonnet-5-5)
- Task: user will use another model for evals and wants a file (knowledge base) for it to analyse ai-dlc output.
- Changed: `ai-dlc/tools/dlc.py` new `bundle` command (one capped `.dlc/bundle.json` with consistency checks); `ai-dlc/EVALUATOR_KB.md` (how to read/weigh records, no rubric, cites events, flags are indicators); +6 tests (16 passed, 1 skipped).
- Not verified: no other model has been tried with the KB; checks are heuristics.

## 2026-12-23 (trial) — Claude Code (claude-sonnet-5-5)
- Task: tried `ai-dlc` inspect mode on this evaluator project (on a scratchpad copy; repo not modified by the trial).
- Result: scan, brief (inferred), `dlc run` pytest 75 passed, headless static inspection of examples/campus_queue, report and dossier produced. First test run failed only because the inspector's copy lacked `.github` (logged as such). GUI not exercised; owner not asked for the brief.
- Tool fix: scan no longer counts `conftest.py` as a test file (+1 test). ai-dlc tests: see run result below.

## 2026-12-23 (final) — Claude Code (claude-sonnet-5-5)
- Task: user confirmed name `ai-dlc` and asked to delete `participant_kit/`.
- Changed: deleted `participant_kit/` and `tests/test_participant_kit.py` (its subject no longer exists; no other test touched); README section now points to `ai-dlc/`; memory updated. Older log entries mentioning the kit are history.

## 2026-12-23 (latest) — Claude Code (claude-sonnet-5-5)
- Task: user wants a STANDALONE AI development lifecycle (no app/evaluator), minimal time overhead, info captured while building, and finished folders inspected by the owner's own agent. Name not given (message was cut off); working name **AI-DLC**, folder `ai-dlc/`.
- Changed: new `ai-dlc/` (README, DLC.md, INSPECT.md, PROMPTS.md, `tools/dlc.py` with init/log/run/scan/report/check, `tests/test_dlc.py` + conftest). Not wired into the evaluator or its policy.
- Commands: ai-dlc tests → 9 passed, 1 skipped (symlink test needs privilege on Windows); `check_policy.py` 6 passed; full `pytest -q` run (see STATUS).
- Not verified: no real agent trial; symlink handling untested on this machine; secret scan is pattern-based and flags test fixtures.

## 2026-12-23 (later) — Claude Code (claude-sonnet-5-5)
- Task: user asked for a clean participant folder (ADLC-style), given before building and droppable into existing builds; high quality, 48h-aware, tests the developer, not slow.
- Changed: new `participant_kit/` (README, AGENT, PROMPTS, TIMEBOX_48H, QUALITY_BAR, HUMAN_CHECKPOINTS, RETROFIT, template/schema/example JSON, `tools/validate_evaluation.py`); `tests/test_participant_kit.py` (27 tests); README link; DECISIONS/STATUS.
- Commands: `tools\check_policy.py` → 6 passed; `pytest -q` → 102 passed. One doc-wording test string was made case-insensitive; no behavior check weakened.
- Not verified: no real agent/team trial. Schema JSON is documentation; the validator is authoritative.

## 2026-12-23 — Codex (GPT-6)
- Task: elaborate the file-only participant-agent evaluation plan for Claude handoff.
- Changed: `docs/FILE_ONLY_EVALUATOR_PLAN.md`, `memory/STATUS.md`, `memory/SESSION_LOG.md`.
- Commands: read project memory/protocol, plan and participant starter; `tools/check_policy.py` passed all 6 limited checks; pytest not run (documentation-only change).
- Unfinished: organizer approval of participant rules and any scoring-policy changes; schema, local inference and calibration not implemented.

## 2026-12-23 — Claude Code (claude-sonnet-5-5)
- Task: create shared memory folder for other AI/Claude sessions.
- Changed: added `memory/*`, `CLAUDE.md`, pointer line in `AGENTS.md`.
- Commands: `tools\check_policy.py` → 6 checks passed; `pytest -q` → 75 passed (2026-12-23).
- Unfinished: none.
