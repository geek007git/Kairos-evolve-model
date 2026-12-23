# ADR-0001: Should the evaluator import ai-dlc records?

**Status:** Proposed (nothing implemented; depends on an organizer decision, see Consequences)
**Date:** 2026-12-23
**Deciders:** Project owner (decides). Technical/security reviewer and rubric lead (must review before adoption, per `AI_DLC.md` KAI-003/004/006/008/010).

## Context

`ai-dlc/` is a standalone lifecycle for building and inspecting projects. It writes `.dlc/`
(`brief.md`, `log.jsonl`, `facts.json`, `REPORT.md`). The owner asked that it stay independent of the
evaluator. The evaluator (`kairos_eval/`) scores six public criteria from **observed** evidence and treats
submission content as untrusted data. Facts that matter:

- A `tool_run` entry in `log.jsonl` was produced on the *team's* machine, by a plain text file anyone can
  edit. It is stronger than a typed claim but is not evidence the evaluator or a judge observed.
- Contract rules: claims stay distinct from witnessed facts (KAI-003); prototype and presentation need
  runtime or witnessed evidence (KAI-004); no submitted code runs on the judge host (KAI-006); public
  exports exclude private data (KAI-008); no new network destinations (KAI-010).
- `docs/FILE_ONLY_EVALUATOR_PLAN.md` already proposes a per-team record file, and its use for scoring is
  an open organizer decision.

## Decision

**Option B (proposed):** the evaluator may *optionally* read a team's `.dlc/` folder through an
evaluator-side, read-only adapter. Everything imported is stored as **`claimed`** evidence with its origin
noted ("self-reported" or "tool-run by the team, unverifiable"). Nothing imported is ever `observed`; only a
judge or independent witness can promote it. `ai-dlc/` does not change and gains no evaluator-specific code.

## Options considered

### Option A: No integration (status quo)
| Dimension | Assessment |
|---|---|
| Complexity | None |
| Cost | None |
| Risk | None new |
| Team familiarity | n/a |

**Pros:** keeps `ai-dlc` fully independent; no new attack surface. **Cons:** judges re-derive facts the
team already recorded; the decision log, failures and cuts are invisible to the evaluator.

### Option B: Evaluator-side read-only adapter, imports as claims (proposed)
| Dimension | Assessment |
|---|---|
| Complexity | Low–medium: parse 3 files, map to evidence, cap sizes |
| Cost | About 1–2 days with tests |
| Scalability | Fine: bounded files, no execution |
| Team familiarity | Same patterns as `snapshot.py` and `analysis.py` |

**Pros:** `ai-dlc` stays standalone; consistent with KAI-003/004 because imports are claims; surfaces
decisions, failures and honest limits to judges. **Cons:** value depends on judges trusting claims
enough to follow them up; tamper-evidence is absent; one more import path to harden.

### Option C: Make `ai-dlc` evaluator-aware (shared schema, scoring hints, signed records)
| Dimension | Assessment |
|---|---|
| Complexity | High |
| Cost | Higher and ongoing coupling |
| Scalability | Fine |
| Team familiarity | New (signing, key handling) |

**Pros:** could add tamper evidence. **Cons:** breaks the standalone requirement; a signature proves
who wrote a file, not that its claims are true; key management is new risk and arguably a new rule.

### Option D: Evaluator re-runs the team's recorded commands
**Rejected.** It executes submitted code on the judge host, which KAI-006 prohibits. It would only be
possible inside separately approved disposable isolation that does not exist.

## Trade-off analysis

The choice is between usefulness and trust. B gives judges the team's own account for almost no coupling
and keeps the trust line where the contract draws it: claims are claims. C buys a little tamper evidence
at the price of the owner's independence goal and new key-management risk, while still not proving truth.
D is a policy violation. A is safest but throws away information teams already produced.

## Consequences

- Easier: judges see decisions, failures, cuts and risks with origin labels; teams see their honest
  records used, not ignored.
- Harder: another untrusted input to size-cap, escape and test (injection text, huge logs, malformed JSON,
  path tricks, `.env` never read, secrets redacted in exports).
- No scoring effect: imported items cannot satisfy prototype or presentation witness requirements.
- **Needs an organizer decision first** (already open in the file-only plan): whether team-supplied records
  may be used at all, and what independent observation is required. Until then B stays a design.
- Revisit if organizers publish an observation or attestation mechanism; tamper-evidence (for example
  a hash chain in `log.jsonl`) could then be added to `ai-dlc` as a standalone feature, not an evaluator one.

## Action items

1. [ ] Owner: accept, reject or amend this ADR; if accepted, set Status to Accepted with the date.
2. [ ] Organizers: answer the open file-only questions (use of team records, required observation).
3. [ ] If accepted: write the adapter spec: input caps, field mapping to evidence (`status=claimed`,
       `origin` text), rejection cases, redaction rules for public export.
4. [ ] If accepted: add behavioral tests for the claims-only invariant, hostile `.dlc/` input, oversize logs,
       and "no import path reaches an observed status" before any code ships (KAI-012).
5. [ ] Record the decision in `memory/DECISIONS.md` and the compliance review record.
