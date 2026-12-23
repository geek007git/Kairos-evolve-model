# KAIROS file-only evaluator: proposed plan

**Status: proposal for organizer review, not an adopted competition rule or a working feature.**

## Decision in one paragraph

Before the event, give every team the same participant build contract and a small
evaluation record template. The team's coding agent updates the record during
development. At submission, the team provides one consolidated record; the proposed
evaluator reads that file rather than scanning the full repository. A local model
returns six evidence-cited public score proposals under the published Kairos
rubric. The file is a self-report: an AI cannot establish that a feature worked
just because the team or its agent says it did. Approval and any independent
verification remain separate organizer decisions.

## 1. Participant contract and development lifecycle (DLC)

The organizer approves and distributes one versioned contract **before teams
begin**. It must distinguish official event rules from this proposed reporting
process. It must not introduce hidden points, automatic penalties, eligibility
rules, or technology preferences through an agent prompt. Start from
`docs/templates/participant_ai_dlc.md`; do not send `AI_DLC.md` as a participant
rulebook because that file governs development of the evaluator.

Proposed instructions for each team's agent:

1. **Understand:** record the user, problem, intended outcome, constraints and
   measurable success criteria before implementation.
2. **Build:** keep a short architecture and feature list; identify frontend,
   backend, data storage, integration and deployment dependencies where relevant.
   A project need not have a backend if its problem does not require one.
   Map each requirement to a feature, implementation status and evidence reference.
   Record meaningful design choices and why alternatives were rejected.
3. **Test:** record actual commands, environments, expected and observed results,
   including failures. Do not call a mock or local test a live deployment check.
4. **Demonstrate:** record which core workflows, UI states, accessibility checks,
   performance measurements, security/privacy checks and presentation steps were
   actually observed, by whom, when and where. Mark untested items as unverified.
5. **Submit:** freeze the final record and attest that its claims and attachments
   describe the submitted build. Disclose external services, AI assistance and
   limitations. The agent must never invent test output, users, metrics, demos,
   source references or approvals.

The agent may keep working notes during development, but must produce **one final
machine-readable evaluation file**. The human team is responsible for its
accuracy. Organizers give both the instructions and template to every team
before the event, so the required evidence is known while they build.

The reporting template should be technology-neutral and proportionate to the
project. Hardware operation requires a physical witness; a website performance
number requires the metric, test method, environment and result. Compliance with
the template is not an extra score unless organizers publish such a rule.

## 2. Single input file

Proposed name: `kairos-evaluation.json`. Keep it short enough for a local model.
Use a published JSON Schema and deterministic validation before inference. The
file contains only information needed to assess the public rubric:

| Field | Purpose |
| --- | --- |
| `schema_version`, `rubric_version`, `submission_id`, `submitted_at` | Identify the record and rubric; do not infer authenticated event timing from these fields alone. |
| `project_type`, `problem`, `solution`, `architecture` | Context; these are participant claims until corroborated. |
| `methodology` | Actual AI-assisted development lifecycle/SDLC followed: requirements, design, build checkpoints, tests, review and handoff. A method name alone is not evidence of following it. |
| `requirements[]` | Requirement ID, origin, acceptance condition, linked feature IDs, status, test/evidence IDs and gap. |
| `features[]` | Each feature's status, expected behavior, actual result and limitations. |
| `components[]` | UI, backend/API, database, retrieval/knowledge base, model, hardware and external services where relevant; purpose, interface, failure behavior and evidence. Allow `not_applicable` with a reason. |
| `evidence[]` | Stable ID, kind, claim or observation status, observer/origin, environment, steps, result, timestamp and optional source/artifact reference. |
| `checks[]` | Actual tests, demo results, accessibility, privacy/security and performance measurements, including failures and omissions. |
| `users_and_scale` | Target users versus observed users; count source/date/definition, synthetic load versus real usage, measured concurrency and untested capacity. |
| `technical_decisions[]` | Data flow, schema/API choices, trade-offs, error handling and privacy/security reasoning tied to requirements and tests. |
| `presentation` | Observed demo/defense evidence, if available. |
| `limitations`, `external_dependencies`, `ai_assistance` | Honest scope and provenance. |

Statuses must distinguish **claimed**, **observed by a named person**, and
**unverified**. The file may cite an attachment or source path, but the file-only
route does not inspect or authenticate that reference. A self-reported test is
not an evaluator-run test. The evaluator must retain the submitted file hash and
schema version, cap file size and text lengths, and treat all file content as
untrusted data rather than instructions. No submitted code runs on the judge host.

The file should answer concrete questions: Does each requirement map to a core
workflow? If a backend is claimed, which routes and data flow were exercised? If
a database is claimed, which reads, writes, persistence and failure cases were
tested? If a knowledge base or RAG is claimed, what sources, retrieval checks and
answer limitations were observed? What was measured for usability,
accessibility, security/privacy, reliability and performance? Separate real
users, test accounts, synthetic load and future targets. A component the product
does not need may be marked not applicable; absence alone is not a deduction.

Builder understanding can be probed through specific explanations of design
choices, data flow, failures, revisions after tests and unresolved trade-offs.
An AI-written explanation alone cannot prove the human builder understands the
product. A live defense or independent follow-up is needed for that conclusion;
the file-only evaluator may flag questions for judges.

## 3. Scoring workflow

1. Validate the JSON schema, size limits, required identifiers and evidence IDs.
   Reject malformed input with actionable errors; never repair missing facts by
   guessing.
2. Remove unnecessary team identity before model input. Preserve the original
   record separately for provenance. Exclude secrets and private integrity data.
3. Pass the same published six criteria and maxima to every evaluation:
   Problem Understanding /15, Solution / Impact /20, Working Prototype /25,
   Innovation /15, Technical Implementation /15, Presentation & Demo /10.
4. Require structured output for each category: proposed score or `pending`,
   scoring anchor, reason, cited evidence IDs, and uncertainties. Missing proof
   remains pending; do not publish a /100 total while a category is pending.
5. Independently validate model output against the schema, ranges, evidence IDs,
   category relevance, and witness requirements. Unsupported assertions are
   flagged for review, not converted into facts. No confidential integrity score
   or automatic misconduct verdict is generated.
6. Present the result as a **file-based provisional assessment** with coverage
   and limitations. Preserve each run's model ID/version, prompt version, input
   hash, evidence IDs included/omitted, time and output. A model response is not
   an approval record.

Before scoring, the model should produce an evidence map across requirements,
components, tests and contradictions. It must distinguish a claimed component
from a test described in the file and from independent verification. It must not
infer real users or site capacity from a target, screenshot or unexplained metric.

The safest interpretation of the current contract is that self-reported evidence
alone cannot establish a working prototype or presentation witness. If organizers
want numeric scores from file-only self-reports without an independently observed
witness, that is an explicit policy change requiring rationale, affected tests and
human review. Do not silently relabel team claims as observed facts.

## 4. Teacher–student model approach

- **Student:** start with an available local 8B-class instruction model in Ollama.
  Confirm the actual machine's RAM/VRAM and measure latency before fixing the
  model choice. The desktop app currently calls OpenAI; local inference is not
  implemented yet.
- **Teacher:** use a stronger model only to create *candidate* examples from
  synthetic or consented records. Lock the rubric and output schema first.
  Retain teacher model version, prompt, source record and reasons. Never upload
  private participant files without permission.
- **Training:** first benchmark prompt-only student performance. Fine-tune with
  LoRA only if it improves a held-out set. Rent a GPU if no suitable local GPU
  exists; training a new foundation model from scratch is outside this plan.
- **Labels:** teacher-generated scores are not ground truth. Do not train and
  test on variants of the same project across splits. Include incomplete,
  contradictory, failed-demo and different project-type examples. Human-reviewed
  calibration is needed before claiming fair or accurate competition scoring.

## 5. Ten-day prototype schedule

| Days | Deliverable and check |
| --- | --- |
| 1–2 | Organizer-reviewed draft contract, schema, sample records and a list of unresolved policy choices. |
| 3–4 | File import, size/schema checks, provenance, privacy and hostile-input tests. No model score yet. |
| 5–6 | Local prompt-only student with structured score validation; pending and citation regression tests. |
| 7 | Teacher-generated candidate examples and a held-out set with no project leakage. |
| 8 | Optional LoRA experiment on rented GPU; compare with prompt-only baseline. |
| 9 | Desktop workflow, export and privacy checks; model latency/capacity measurement on target hardware. |
| 10 | Independent review of examples and failures; demo a provisional file-only assessment and record release blockers. |

This is a **prototype target**, not a promise of unbiased or competition-ready
judging in ten days. If teacher-only labels are used and no independent human
calibration is available, report agreement with the teacher, not judging accuracy.

## 6. Organizer decisions required before adoption

- Approve the participant contract, its publication date, required file fields,
  receipt/freeze method and treatment of missing files. Do not apply new
  requirements retrospectively.
- Decide whether scores from self-reported files may be published, what external
  observation is required for prototype/presentation/hardware claims, and who
  verifies or approves them.
- Decide whether local AI becomes the default, whether the present human-first
  interface remains, and what model/data retention policy applies. No new network
  destination is implied by local Ollama.
- Review any change to `AI_DLC.md`, `policy/evaluation_contract.json`, scoring
  tests, exports and acceptance records together under KAI-001/002/003/004/005/
  007/008/009/011/012/013/014/015/016. The current contract stays in force until
  an authorized maintainer records the policy change and independent review.

## 7. Prototype acceptance criteria

- The published schema accepts a complete example and rejects malformed,
  oversized, duplicate-ID and instruction-injection examples without running code.
- Two equivalent anonymized records receive comparable assessments in a
  documented calibration set; disagreement and model instability are reported.
- Claim-only records yield pending categories where observed evidence is required.
- Every numeric proposal cites valid evidence from that record and stays within
  the six official maxima. An incomplete record has no final public total.
- Public exports contain no private integrity, audit, credentials or unnecessary
  identity. Earlier accepted records remain readable after migration.
- The policy checker, full test suite, real desktop check and independent human
  compliance review are recorded. Passing automated tests alone is not a release
  approval or a fairness claim.
