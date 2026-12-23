# Author handoff — development rulebook and compliance checks

## Author section

- Task: create constraints that people and their AI coding tools follow, with
  evidence-based evaluation of whether the implementation followed them.
- Scope: this evaluator's contributors. A separate participant starter is labelled
  nonofficial and requires organizer adoption before use.
- Human owner: project owner; actual reviewer names have not been assigned.
- Author assistance: Codex drafted the files, implemented the checker and ran tests.
- Relevant rule IDs: KAI-001, KAI-002, KAI-006, KAI-010, KAI-012, KAI-013,
  KAI-014, KAI-015 and KAI-016. All 16 rules have a verification/reviewer mapping.
- Authorization: the user's explicit request to create this rules-and-evaluation system.

## What changed

- Root `AGENTS.md` directs AI contributors to the master `AI_DLC.md` and the
  machine-readable policy contract.
- The rulebook defines lifecycle stages, constraints, human responsibility,
  traceability and policy-change handling without claiming guaranteed AI obedience.
- A standalone, non-executing policy checker validates selected local invariants.
  Violation fixtures prove that rubric drift, disabled/missing required tests,
  selected unsafe execution APIs and unapproved hosts are rejected.
- A GitHub workflow and PR template are prepared locally. No remote settings,
  reviewer assignments or branch protections were changed.
- Task, independent review and optional participant-contract templates are included.

## Actual validation on 2026-12-20

1. `.venv\Scripts\python.exe tools\check_policy.py`
   - Six limited automated checks passed.
   - Output explicitly retains independent human review as required.
2. `$env:QT_QPA_PLATFORM = 'offscreen'; .venv\Scripts\python.exe -m pytest -q --tb=short`
   - **53 passed** in the local run.
   - This exercises the test suite under the Qt mode configured in the CI template.
   - It does not establish that GitHub-hosted CI has run.
3. Official Codex instruction discovery and GitHub protected-branch documentation
   were read. The action tag refs used in the workflow were resolved through the
   GitHub API before pinning their commits.

No real model call, participant code execution, new live physical demo,
fairness benchmark or organizer approval was performed for this change. No UI
layout changed in this task, so a new visual-layout test was not required.

## Remaining independent checks

- Review rule language against the owner's intended development process.
- Assign actual human owners and reviewers; ensure the author cannot self-approve.
- Review policy/checker/CI diffs, including the boundaries that static checks cannot prove.
- Confirm official event policy before applying any participant-facing contract.
- Publish to the intended repository and configure required checks/approvals if authorized.
- Record the human adoption and release decision separately.

## Human acceptance — intentionally blank

- Independent reviewer:
- Qualified domain reviewer, if applicable:
- Conflict check:
- Findings / changes requested:
- Adoption or release decision and attributable reference:
- Date:

Status: **author work complete; independent human adoption/release review unverified**.
Automated checks passing is not a complete compliance or fairness claim.

