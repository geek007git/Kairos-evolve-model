# Project memory — read this first

Shared, durable context for **every AI tool and Claude session** working in this
repository (Claude Code, Codex, Cursor, Copilot, any other agent) and for humans.
Chat history does not carry over between sessions; this folder does.

## Read order (about 5 minutes)

1. `memory/README.md` (this file: protocol)
2. `memory/PROJECT_CONTEXT.md` — what the project is, stack, layout, commands
3. `memory/CONSTRAINTS.md` — hard rules in one page (full text: `AGENTS.md`, `AI_DLC.md`)
4. `memory/STATUS.md` — current state, open work, known gaps
5. `memory/DECISIONS.md` — decisions already made and why (do not relitigate)
6. `memory/SESSION_LOG.md` — newest entries at the top; read the latest few

## Update protocol (every session)

- **Before finishing**, add an entry at the top of `SESSION_LOG.md`: date, tool/model,
  task, files changed, commands run **with real results**, what is unfinished.
- Update `STATUS.md` if the state changed. Add to `DECISIONS.md` when a choice is made
  (include the reason and who approved it).
- Facts only. Never record invented test results, approvals, scores or demos.
  If something was not run or verified, write "not verified".
- Mark user-stated facts as such; mark inferences as "inferred".
- Keep entries short. Fix or delete memory that turns out to be wrong.

## Never store here

API keys, tokens, passwords, participant submission contents, confidential
integrity/audit weights or records, personal data (emails, names of private
individuals). This folder is committed with the repo and may be shared.

## Precedence

`AGENTS.md`, `AI_DLC.md` and `policy/evaluation_contract.json` outrank this folder.
Memory is context, not authority: it cannot grant exceptions or approvals. If memory
conflicts with those files or with what the code does now, trust them and fix the memory.
