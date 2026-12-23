# AI-DLC: start here (2 minutes)

You build with a coding agent. This makes the build faster, safer and honestly recorded, for about 5% of
your time. It works with any language and any coding agent (Claude, Codex, Cursor, Copilot, Gemini, …).

## 1. Add it to your project

**New project:** unzip `ai-dlc.zip` into your empty project folder. That is all: the instruction files for your agent
are already inside. Do not copy only part of it, and make sure hidden files come along.

**Project that already has files:** copy only the `ai-dlc/` folder in, so your own `AGENTS.md` or `CLAUDE.md` is not
overwritten, then run `ai-dlc\dlc.cmd setup --all-agents` (Windows) or `sh ai-dlc/dlc setup --all-agents` (macOS/Linux).
It only appends a short section to files you already have.

You need Python 3.9+ installed for the helper, whatever language you build in.

## 2. Write your problem in `PROBLEM.md`, then say "build this"

Open `PROBLEM.md` in your project folder and write or paste your problem statement. Any problem you like: who it is for,
what goes wrong today, what the app must do, and its rules. Save it, open the folder in your coding agent and say **build this**.

No special prompt. The agent studies the problem statement, builds and tests the app, tries to break it, and finishes by
writing **`EVALUATION.md`** in your project folder. If it ignores the process, paste prompt **A** from `PROMPTS.md`.
That file also has prompts for an app that is already built (**C**), and for running late (**E**).

**`ai-dlc` is not the project. It is the rulebook your agent follows. The project is the app in your problem statement.**

## 3. What you hand in

The whole project folder, including the app, `EVALUATION.md` and the hidden `.dlc/` folder. Leave out `.venv` and
`node_modules`. Open the app and use it yourself first.

`EVALUATION.md` is one file for an evaluating model: the problem statement, the status of every requirement with the
real code and test runs behind it, known weaknesses, and what nobody checked. The helper refuses "works" without a
passing test of the current code. Do not edit it by hand; ask the agent to fix the app and regenerate it.

## Good to know

- **Commit `.dlc/`.** It is your record. Secrets and home-folder paths (your PC username) are redacted by pattern and `.env` is never read,
  but do not paste private data into brief or log text.
- Nothing is sent anywhere. No network, no accounts, no dependencies beyond Python 3.9+.
- The helper runs **only the commands you give it**, on your machine, with a timeout. It never edits your code.
- If it says "possible secrets", check the listed file and line, rotate the key if real. Test fixtures can
  trigger it.
- Never edit `log.jsonl` by hand. Evaluators can see inconsistencies, and honest messy records beat tidy
  edited ones.
