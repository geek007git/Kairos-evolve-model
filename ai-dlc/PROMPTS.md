# Prompts (paste one into your coding agent)

Put this folder in your project root as `ai-dlc/` and run `setup` (see `START_HERE.md`). That adds the pointer to
your agent's instruction files for you. If your agent does not read any instruction file, the prompts below are enough.
In the prompts, `dlc` means the launcher (`ai-dlc\dlc.cmd` on Windows, `./ai-dlc/dlc` elsewhere).

## A. New project

```
Read ai-dlc/DLC.md and follow it. Run `dlc init` (the ai-dlc launcher), then ask me at most five
questions (each with a default I can accept) so I can fill .dlc/brief.md in my own words. Write no code
until the brief is filled. Run tests only through `dlc run`, log decisions/failures/cuts as they happen,
and keep the whole process under about 5% of the time. Never invent results. I answer the
understanding questions myself.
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
Read ai-dlc/DLC.md. We are partway through. Run `dlc init` and `dlc scan`, ask me the brief questions
about what we are really building now, run the tests through `dlc run`, log the key decisions and cuts
we already made (say they are reconstructed), then continue from the right phase.
```

## D. Close and report

```
Do Phase 5 of ai-dlc/DLC.md: fresh-clone run, `dlc scan`, `dlc check`, `dlc report`. Ask me the three
understanding questions. Then tell me plainly what is verified, what is only claimed, the weakest parts,
and what to fix next.
```

## E. Running late

```
We are behind. Apply the 30-minute rule and the cut order from ai-dlc/DLC.md. Propose what to cut and
what it costs the core workflow, then wait for my decision.
```
