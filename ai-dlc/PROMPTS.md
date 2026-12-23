# Prompts (paste one into your coding agent)

**You normally need no prompt.** With the kit in your project, write your problem statement in `PROBLEM.md` and tell the
agent "build this". Use these only if your agent ignores its instruction files, or for a special case.

Put this folder in your project root as `ai-dlc/` and run `setup` (see `START_HERE.md`). That adds the pointer to
your agent's instruction files for you. If your agent does not read any instruction file, the prompts below are enough.
In the prompts, `dlc` means the launcher (`ai-dlc\dlc.cmd` on Windows, `./ai-dlc/dlc` elsewhere).

## A. New project

```
Read ai-dlc/DLC.md and follow it. My problem statement is in PROBLEM.md. Run `dlc next` (the
ai-dlc launcher), do the one step it prints, and run it again after each step until it says DONE. Fill the brief yourself
and do not wait for me. Run tests only through `dlc run`, log failures and cuts as they happen, and never invent results.
Finish with an honest EVALUATION.md.
```

## B. Existing project (inspect and hand me the info)

```
Read ai-dlc/INSPECT.md and follow it exactly. Inspect this project: run `dlc scan`, read the code, ask me
the five brief questions, run its own install/test/start commands only through `dlc run`, exercise the
core workflow with me, then write .dlc/DOSSIER.md and give me the summary. Do not change code, do not
trust the README without running it, never print secrets, and label everything you did not verify.
```

## C. Mid-project catch-up (started building without it)

```
Read ai-dlc/DLC.md. The app is already built or partly built. My problem statement is in
PROBLEM.md. Run `dlc next` and do each step it prints until it says DONE. Study the existing code yourself; do
not ask me about it. Keep what works. Run the tests through `dlc run`. Log earlier decisions as reconstructed. Finish with
an honest EVALUATION.md that also reports what is missing or broken.
```

## D. Close and report

```
Do Phase 5 of ai-dlc/DLC.md. Re-read the problem statement and the code, run all tests through `dlc run`, and write
EVALUATION.md with `dlc evaluation`. Check every requirement and rule separately. Lower any claim you cannot prove.
Do not change the app. Then tell me the weakest parts.
```

## E. Running late

```
We are behind. Apply the 30-minute rule and the cut order from ai-dlc/DLC.md. Propose what to cut and
what it costs the core workflow, then wait for my decision.
```
