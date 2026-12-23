# Decisions (newest first)

Format: date — decision — why — approved by.

- 2026-12-23 — `ai-dlc` no longer requires human brief or understanding answers; the coding agent writes them and a tool-checked `EVALUATION.md` that the owner's model evaluates. The KAIROS evaluator's own rules (observed evidence, human approval) are unchanged. — User request.

- 2026-12-23 — `ai-dlc` recommends committing `.dlc/` (it is the record; secrets redacted, `.env` never read). Distributed as a copy-in folder; `setup` only appends pointers to agent files. — Assistant default; owner to confirm.
- 2026-12-23 — ADR-0001 PROPOSED (not decided): evaluator may read `.dlc/` via an evaluator-side read-only adapter, imports only as `claimed`; `ai-dlc` stays standalone. See `docs/adr/0001-evaluator-reads-ai-dlc-records.md`. — Awaiting owner and organizer decision.
- 2026-12-23 — Named the standalone lifecycle `ai-dlc`; deleted `participant_kit/` and its tests (superseded). — User request.
- 2026-12-23 — User wants a standalone lifecycle ("AI-DLC", working name) with no evaluator/app ties: ~5% overhead, capture as side effect of building (`dlc run/log`), inspect mode for finished folders producing a dossier. — User request. Name pending.
- 2026-12-23 — (SUPERSEDED, folder deleted) Built `participant_kit/` (proposal) from the file-only plan: agent lifecycle with gates, 48h timebox, quality bar, human understanding checkpoints, retrofit path, record template + stdlib validator with size caps for fast local-model reads. Added optional `builder_understanding`, `attestation`, `retrofit` fields beyond the plan's table. — User asked for a clean folder given before building and droppable into existing builds. — project owner (request); organizer adoption still pending.
- 2026-12-20 — Rulebook scoped to evaluator development; participant contract is a
  separate non-official starter (`docs/templates/participant_ai_dlc.md`). — Avoid
  retroactive participant penalties. — project owner.
- 2026-12-20 — Human judging + classic desktop UI are the default; AI optional. — Keeps
  humans accountable for scores. — project owner.
- 2026-12-23 — Added `memory/` as shared cross-session context. — Sessions lose chat
  history. — project owner (user request).
