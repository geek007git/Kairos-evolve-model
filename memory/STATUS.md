# Current status

_Last updated: 2026-12-23_

## State
- Desktop app, rulebook, policy checker, CI workflow template and templates exist.
- Last recorded validation (2026-12-20, `docs/reviews/2026-12-20-ai-dlc-setup.md`):
  policy checker 6 checks passed; pytest 53 passed. Re-run 2026-12-23 after the participant kit: checker 6 passed, pytest 102 passed.
- GitHub remote is set; required checks and reviewer assignments are not configured. Named human reviewers are not appointed.
- `docs/FILE_ONLY_EVALUATOR_PLAN.md` is a **proposal** for organizer review, not an
  adopted rule or working feature. It now covers a participant-agent contract,
  one final evidence file, requirement/component traceability, development
  methodology, user/scale claims and teacher–student local scoring.

## Open / next
- Organizer must decide whether and how a file-only self-report can support
  numeric scores under the existing observed-evidence and human-approval rules.
- The participant contract, input schema, local inference and calibration are
  proposed only; no file-only evaluator has been implemented or validated.


- `ai-dlc/` is a separate standalone lifecycle (name confirmed by the user 2026-12-23). It is independent of the evaluator. `participant_kit/` was deleted at the user's request; the evaluator still has no importer for a participant record file.

## Known gaps
- Checker covers selected invariants only; independent human review still required.
- Under git since 2026-12-23 (`main`, remote `geek007git/Kairos-evolve-model`); CI results there not verified.
