# KAIROS 2027 — human evaluation team playbook

## Purpose and authority

For development work, every pod and its coding assistant must read
[`AI_DLC.md`](../AI_DLC.md) and the applicable [`AGENTS.md`](../AGENTS.md).
Use rule IDs in handoffs and the independent compliance review template when
accepting evaluator changes. These internal constraints do not create extra
participant penalties or change the official competition score.

Use the team for work that depends on firsthand observation, domain knowledge,
interviews, physical devices, independent investigation and accountable judgment.
The desktop app records evidence and calculates totals. People establish whether
claims are true and approve scores. An AI suggestion, if enabled, is a lead to
investigate, never a finding or an authority.

This is a proposed operating plan, not a change to published Kairos rules. The
official public categories remain Problem Understanding /15, Solution / Impact
/20, Working Prototype /25, Innovation /15, Technical Implementation /15 and
Presentation & Demo /10. Confidential integrity /100 remains restricted to
authorized judges using the organizer's private rubric. Do not invent its weights.

Sources: [Kairos rules](https://www.kairos2027.in/rules),
[tracks](https://www.kairos2027.in/tracks),
[schedule](https://www.kairos2027.in/schedule). Baseline: website inspected on
December 20, 2026. Organizers must confirm any subsequent changes. Offline tracks
were not publicly named at inspection time; prepare adaptable checklists.

## Assign people without creating unnecessary meetings

Default preparation structure: **10 pods of 3 people = 30 people**. Each pod has
a lead, an investigator and an independent checker. Assign actual names in
`team_assignments.csv`. These are staffing defaults, not claims about your team.

- With 20 people, use two per pod; a neighboring pod independently checks work.
- With 40–50 people, add investigators to prototype testing, usability, hardware
  and calibration. Avoid making every pod equally large just to fill seats.
- With fewer people, combine Pods 1+10, 2+6, 3+8 and 4+7. Keep final sign-off
  independent from the person who created the evidence.
- Judge status requires organizer authorization and relevant experience; being
  a volunteer or a developer alone does not grant scoring authority.
- Work below concerns evaluation preparation and event judging. Platform feature
  coding is a separate backlog; do not consume the whole human team writing code
  that Codex can implement from a well-tested specification.

## Pod 1 — rubric and scoring examples

**Skills:** judging experience, clear writing; one technical reviewer.

**Find:** where two reasonable judges could interpret a criterion differently;
where the same weakness might be deducted twice; what a good 48-hour prototype
looks like in software, hardware and hybrid form.

**Do:** independently score six deliberately varied practice projects. Discuss
differences after the first scores are locked. Write examples at 0%, 25%, 50%,
75% and 100% of each category's maximum. Explain interpolation and when to leave
a score pending. Distinguish confirmed failure from an unavailable test setup.

**Deliver:** `rubric_anchors.md`, six annotated example scorecards and an ambiguity
log with proposed resolutions. Mark proposed policy separately from official rules.

**Done when:** the evaluation lead signs off; every anchor cites concrete
observable evidence, all maxima total 100 and there is no separate design bonus
or unsupported vendor bonus. The independent checker can apply the examples.

**Human value:** deciding what counts as good work in this event and resolving
value judgments is a governance responsibility.

## Pod 2 — problem understanding and real impact

**Skills:** user research, domain knowledge, interviewing; nontechnical volunteers
can contribute strongly.

**Find:** the actual intended user, existing workflow, relevant constraint,
baseline alternative and the evidence behind each claimed improvement.

**Do:** prepare a short neutral interview guide. For at least five practice
projects, speak with a consenting intended user or suitable domain reviewer.
Record who was consulted by role, what was observed, and what remains unknown.
Where user access is unavailable, mark the claim unverified; do not manufacture
interviews or demand validation that teams could not reasonably obtain.

**Deliver:** five problem/impact evidence sheets, the interview guide and a list
of unsupported claim patterns for judges to investigate.

**Done when:** every claimed benefit is marked measured, observed, reported or
speculative, with the measurement method or source recorded. Clearly distinguish
an idea with promise from a demonstrated outcome.

**Human value:** talking to users and interpreting real-world constraints.

## Pod 3 — functional QA and reproducibility

**Skills:** manual QA, API testing, debugging and recording reproducible results.

**Find:** whether core workflows work beyond the prepared happy-path demo; whether
data changes persist; what happens on invalid input and service failure.

**Do:** write at least 12 reusable test recipes covering first use, empty states,
invalid input, refresh/restart, repeated actions, unavailable external services
and recovery. Apply only cases relevant to the project. Reproduce on at least
six practice projects inside disposable isolated environments. Record exact
source, dependencies, commands, expected result, actual result and limitations.

**Deliver:** `functional_test_catalog.csv`, six execution records and a triage
list distinguishing project defect, environment failure and unknown result.

**Done when:** a second person can reproduce each claimed failure or explicitly
records why reproduction failed. Logs and screenshots refer to the evaluated
source. No participant scripts are run on personal or judge workstations.

**Human value:** adaptive exploration, noticing deceptive demos and determining
why a test failed. Tools can execute checks; people interpret their relevance.

## Pod 4 — architecture and technical review

**Skills:** experienced developers covering the likely languages and application
types. Assign language/domain specialists when track details become available.

**Find:** where the real business logic lives, how data moves, what is stubbed,
which third-party components are used and which engineering trade-offs matter.

**Do:** trace one core user action through interface, backend, persistence and
external services for six practice projects. Ask the builders to explain a
specific code path and failure mode. Record what can be established from source
versus what needs a test. Include ordinary defensive checks such as input handling,
credential exposure and access-control behavior in authorized isolated fixtures.

**Deliver:** six architecture maps, file/line evidence and a reusable technical
defense question bank. Do not produce generic style complaints.

**Done when:** another reviewer can follow each map, verify its references and
identify at least one justified trade-off. Complexity and lines of code do not
automatically earn marks. Testing must remain authorized defensive verification;
do not attempt to defeat cryptographic protections.

**Human value:** checking whether builders understand their own implementation
and judging appropriate complexity in context.

## Pod 5 — hardware and hybrid verification

**Skills:** embedded systems, electronics and physical demonstration experience.

**Find:** whether a real sensor/actuator path operates, whether telemetry matches
physical events and where simulation or manual input substitutes for hardware.

**Do:** design six low-risk demonstration recipes: change a sensor input, observe
the corresponding software state, repeat after a reset, disconnect/reconnect an
approved component and record latency where relevant. Use only appropriate
educational low-voltage setups. Do not create unsafe fault conditions.

**Deliver:** a witnessed-demo checklist, six recipes, bill-of-materials review
form and at least two practice verification records if hardware is available.

**Done when:** physical observations are distinguished from footage and simulation;
the witness can connect a physical change to an observed software output. If
equipment is unavailable, report the gap and schedule an actual rehearsal.

**Human value:** physical observation and safety judgment cannot come from reading
firmware or watching a screenshot alone.

## Pod 6 — innovation and attribution research

**Skills:** research, source checking and technical comparison.

**Find:** the closest relevant existing approaches; the team's actual original
contribution; whether third-party code and components are acknowledged.

**Do:** for six practice projects, identify up to three genuinely comparable
alternatives. Record dated primary sources and compare the specific feature,
constraint or architectural choice. Describe the contribution accurately even
when the broader idea is not new.

**Deliver:** six short comparison briefs, a source list and questions that help
builders explain their contribution.

**Done when:** every novelty concern has an attributable source and a fair
comparison. Do not infer plagiarism or AI authorship from writing/coding style,
dependency choice or similarity of common boilerplate. Suspicions go privately
to authorized integrity reviewers, not onto public accusations.

**Human value:** nuanced originality assessment and responsible source attribution.

## Pod 7 — provenance and integrity evidence

**Skills:** Git, event operations and careful handling of sensitive records.

**Find:** what source was actually submitted, when the event system received it,
what third-party starting material was declared and whether defense explanations
match the implementation.

**Do:** rehearse normal pushes, delayed webhook delivery, missing events, a
force-push, altered author timestamps, branch changes and a post-freeze push on
organizer-owned test repositories. Design the incident record and evidence chain.
Do not test these behaviors against participant repositories without permission.

**Deliver:** eight provenance test records, `integrity_evidence_protocol.md` and
an organizer-approved list of escalation owners.

**Done when:** Git author dates are not treated as trusted server receipt times;
transport delay is distinguished from a late submission; every concern identifies
its evidence and uncertainty. The current desktop app has no event webhook feed,
so webhook claims require a separate verified integration or organizer records.

**Human value:** investigating competing explanations and making accountable
integrity decisions. Commit counts, typing speed and suspicion are not verdicts.

## Pod 8 — usability and accessibility

**Skills:** UX, accessibility and representative users; useful work for
nontechnical volunteers with a clear observation guide.

**Find:** where a new user gets stuck, whether important tasks can be completed,
and whether access needs change the experience.

**Do:** write five task-based scenarios and run short observed sessions with
at least three fresh users across three practice projects. Use keyboard-only
navigation, visible focus, labels, contrast and zoom checks where relevant.
Record task completion and obstacles; do not turn personal aesthetic preference
into a universal quality rule. For APIs, assess developer onboarding and interface
clarity; for devices, assess physical controls and feedback.

**Deliver:** observation sheets, prioritized usability findings and a short
judge-facing checklist. The [W3C preliminary accessibility checks](https://www.w3.org/WAI/test-evaluate/preliminary/)
are a starting point, not a complete accessibility certification.

**Done when:** every finding includes a task, observation and consequence, and
the reviewer states which official category it informs without adding marks.

**Human value:** directly observing confusion, accessibility barriers and actual
task success rather than inferring them from attractive screens.

## Pod 9 — calibration and bias checks

**Skills:** evaluation design, statistics and independent judgment.

**Find:** which criteria produce large disagreement, whether panels differ in
severity and whether irrelevant identity/presentation changes affect decisions.

**Do:** coordinate 30 practice projects, with three authorized reviewers scoring
each independently. Reserve 10 for a held-out rehearsal after rubric changes.
Use consented or organizer-created material. Test matched variants with different
team metadata or README polish while implementation stays the same. Do not
misrepresent tiny samples as proof of demographic fairness.

**Deliver:** anonymized score matrix, per-category disagreement report,
calibration decisions and a proposed panel-normalization policy for organizer
approval. Record conflicts of interest and missing ratings.

**Done when:** raw scores are retained, the average and spread are reported,
held-out projects were not used to tune anchors, and unresolved disagreement
has an escalation path. Human judges also have biases; training and independent
review are necessary. See the [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)
for measurement and governance context if optional AI is evaluated.

**Human value:** establishing the reference standard and deciding what errors
are acceptable. Neither a model nor one judge defines ground truth alone.

## Pod 10 — platform QA and event rehearsal

**Skills:** QA, judging operations, organization and reporting.

**Find:** points where the evaluator loses records, mixes submissions, misstates
coverage, leaks confidential notes or slows judges down.

**Do:** rehearse intake → freeze → inspect → record evidence → assess → approve
→ export → reopen. Test interrupted attempts, unsupported source types, missing
credentials, a failed runtime check and an appeal. Time actual human actions.
Verify behavior rather than only counting passing automated tests.

**Deliver:** at least 12 end-to-end test records, an issue list with reproduction
steps, a judge quick-start guide and a timed rehearsal report.

**Done when:** no known data-loss or confidential-export defect remains unresolved;
judges can complete the workflow without developer intervention; remaining
limitations are written down. The desktop edition is local, not a shared service:
do not pass its SQLite file around or attempt concurrent network-folder editing.

**Human value:** catching operational failure and confusing wording that isolated
code tests miss.

## Shared evidence and acceptance format

Use `templates/review_record.csv`. Each finding must include submission/evaluation
ID, frozen source, checkpoint, observer, task or claim, expected vs actual behavior,
verification status, source reference or artifact, limitations and an independent
checker. Do not attach credentials, unnecessary personal information or private
integrity material to public records.

Use these labels consistently:

- **Observed:** the named person directly inspected or witnessed the stated fact.
- **Claimed:** a participant or document says it is true; it is not corroborated.
- **Unverified:** the available setup or evidence does not settle the question.

Separate severity of a finding from a category score. Repeated symptoms of the
same defect should not automatically cause multiple deductions. A genuine failure
can justify a low score; lack of evidence should leave the relevant score pending.

Every handoff includes: the artifact, supporting evidence, unresolved questions,
proposed changes, and the independent checker's acceptance. Use
`templates/pod_handoff.md`. Nobody signs off their own work alone.

## Four preparation sessions

1. **Kickoff, 60–90 minutes:** assign named owners, establish permissions, select
   shared practice projects and lock the evidence format. Pod 1 drafts anchors.
2. **Independent investigation, 1–2 working days:** each pod produces the first
   artifacts above. Pods 3/4/5 share source snapshots to avoid incompatible evidence.
3. **Cross-check, half a day:** neighboring pods verify references and reproduce
   findings; Pod 9 compares blinded scorecards after they are submitted.
4. **Rehearsal, half a day:** Pod 10 runs the whole flow. Resolve critical defects;
   freeze approved judging instructions. These are suggested timeboxes, not event rules.

## Event-day deployment — separate from preparation pods

Reassign people; do not assume the same person can investigate, judge and act as
runner simultaneously. For a **proposed 30-person operational roster**:

| Role | People | Responsibility |
| --- | ---: | --- |
| Eight judging panels, two authorized judges per panel | 16 | Independently assess the same observed demonstration; record separate reasons before reconciliation |
| One runner/evidence recorder per panel | 8 | Queue, commit/evidence IDs, timekeeping and unresolved-evidence handoffs; no scoring authority |
| Calibration and score-check desk | 3 | Check completeness, arithmetic, inconsistencies and approved panel policy |
| Independent appeal/integrity reviewers | 2 | Private investigation and recusal replacement; exclude anyone involved in the appealed decision |
| Evaluation lead | 1 | Assignment, exceptions and release of organizer-approved results |

Prepare this staffing against the actual authorized judge roster. A two-judge
panel gives two independent ratings, not two independent panel visits. Include
overlapping/common practice projects when studying panel severity.

Capacity example, not an official timetable: at 10 minutes per booth review,
75 teams across eight parallel panels need `ceil(75/8) × 10 = 100 minutes`, plus
20 minutes of movement/buffer. The ten-minute allocation could contain four
minutes demo, three questions and three recording. Rehearse it; do not promise
this throughput from arithmetic alone. Confirm how booth review, hardware demos
and the published top-stage schedule fit together. Not all 75 demos can run
sequentially on one stage in the same short slot.

The current local application does not provide shared judge accounts or merge
multiple judges' decisions. Use the scorecard template for independent first
ratings and have the authorized recorder retain/export agreed decisions. Pod 10
must rehearse the chosen collection process. A shared multi-user service needs
separate development and testing before replacing that process.

## What to give Codex after the team investigates

Give Codex concrete evidence-backed implementation tickets: the failing workflow,
frozen fixture, reproduction steps, expected behavior and acceptance check.
Good examples: a validated runtime adapter specification, a confirmed intake
failure, an accessibility barrier, a judge-assignment rule or an approved
normalization policy. Keep interviews, live witnessing, ethical judgment,
appeals and final score approval with people.

The [MLH judging-plan guide](https://github.com/MLH/mlh-hackathon-organizer-guide/blob/master/general-information/judging-and-submissions/judging-plan.md)
is useful for rehearsal and capacity planning. Its criteria and timing suggestions
do not replace Kairos's published rubric or organizer decisions.

