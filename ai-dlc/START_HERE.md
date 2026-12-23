# AI-DLC: start here (2 minutes)

You build with a coding agent. This makes the build faster, safer and honestly recorded, for about 5% of
your time. It works with any language and any coding agent (Claude, Codex, Cursor, Copilot, Gemini, …).

## 1. Install (once per project, 30 seconds)

Copy this folder into your project root so it is `your-project/ai-dlc/`. Then run **one** of:

| Your system | Command |
|---|---|
| Windows | `ai-dlc\dlc.cmd setup` |
| macOS / Linux | `./ai-dlc/dlc setup` |
| Any (if the above fail) | `python ai-dlc/tools/dlc.py setup` (try `python3` or `py` if `python` is not found) |

`setup` adds a short pointer to your agent's instruction files (`AGENTS.md`, `CLAUDE.md`, and
`.cursorrules`, `.windsurfrules`, `GEMINI.md`, `.github/copilot-instructions.md` if they exist). It only
appends, never rewrites your content, and is safe to run again. It also creates `.dlc/`.

## 2. Start your agent and paste one prompt from `PROMPTS.md`

| Situation | Prompt |
|---|---|
| Starting a new project | **A** |
| Project already exists | **B** (the agent inspects it and gives you a dossier) |
| Already building, no AI-DLC yet | **C** |
| Wrapping up | **D** |
| Running late | **E** |

## 3. What you do

- **Write the brief yourself** (`.dlc/brief.md`: user, problem, core workflow, how you'll measure it,
  limits, what you won't build). Your agent will ask. A vague brief gives a vague product.
- **Answer the understanding questions yourself.** Your agent never answers for you. Telling it "answer
  yourself" does not work: it will stop and ask again. One rough sentence in any language is enough.
- **Let the agent run tests through the helper** so results are real, not typed.
- Read `.dlc/REPORT.md` before you demo or submit.

## 4. What you get

`.dlc/REPORT.md` (what happened and what is verified), `.dlc/bundle.json` (one compact file for any
evaluating model, made with `dlc bundle`) and, after an inspection, `.dlc/DOSSIER.md`.

## Good to know

- **Commit `.dlc/`.** It is your record. Secrets and home-folder paths (your PC username) are redacted by pattern and `.env` is never read,
  but do not paste private data into brief or log text.
- Nothing is sent anywhere. No network, no accounts, no dependencies beyond Python 3.9+.
- The helper runs **only the commands you give it**, on your machine, with a timeout. It never edits your code.
- If it says "possible secrets", check the listed file and line, rotate the key if real. Test fixtures can
  trigger it.
- Never edit `log.jsonl` by hand. Evaluators can see inconsistencies, and honest messy records beat tidy
  edited ones.
