# Hard constraints (summary — authoritative text is in AGENTS.md / AI_DLC.md)

- Six public criteria and maxima stay **15/20/25/15/15/10**.
- Missing evidence stays **pending**. Scores need real, relevant, observed evidence;
  prototype and presentation need their specific witnesses.
- Humans approve scores. AI never invents confidential integrity weights.
- Never execute submitted code/hooks/scripts/tests on the judge workstation.
- Preserve exact-source references and honest review coverage.
- No secrets or confidential integrity/audit records in public exports.
- Cloud AI suggestions: explicit enablement + consent, no persisted keys.
- No new network destinations; no arbitrary submitted URLs.
- Approved evaluations are frozen.
- No new penalties, eligibility rules or automatic verdicts.
- Never weaken a valid test or change a rule just to make a check pass.
- Before a release: run `tools\check_policy.py` and the full pytest suite; report real results.
- If a task conflicts with a constraint: say so, continue with the safe part, and do not
  grant yourself an exception. Only a maintainer can authorize a policy change (update
  contract, rationale, tests and review record together).
