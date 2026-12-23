"""Versioned public rubric. No inferred confidential scoring weights."""

RUBRIC_VERSION = "kairos-2027-public-2026-12-19-v1"
RULES_URL = "https://www.kairos2027.in/rules"
WINDOW_START = "2027-01-22T12:15:00+05:30"
WINDOW_END = "2027-01-24T12:15:00+05:30"
CHECKPOINTS = ["Checkpoint 1 · Architecture", "Checkpoint 2 · Progress & APIs", "Checkpoint 3 · Final demo"]
CRITERIA = [
    {"id": "problem", "name": "Problem Understanding", "maximum": 15,
     "focus": "Specific users, a clearly supported problem, constraints and success criteria.",
     "anchors": ["No coherent problem identified", "Vague problem; users and constraints unclear", "Clear problem and audience with limited supporting evidence", "Well-supported need, constraints and measurable success criteria", "Exceptional validated understanding with explicit trade-offs and evidence"]},
    {"id": "impact", "name": "Solution / Impact", "maximum": 20,
     "focus": "Fit of the implemented solution to the stated need, feasibility and evidenced benefit.",
     "anchors": ["Solution demonstrably unrelated to the problem", "Weak fit and speculative benefit", "Plausible fit, partial implementation and limited benefit evidence", "Strong fit with a feasible solution and demonstrated useful outcomes", "Compelling, measured benefit and clear feasibility supported by substantial evidence"]},
    {"id": "prototype", "name": "Working Prototype", "maximum": 25,
     "focus": "Observed operation of core workflows, integration and failure handling. Requires runtime or witnessed evidence.",
     "anchors": ["Core workflow observed to fail or be absent", "Minimal workflow works with major blockers", "Core workflow partially works with significant gaps", "Core workflows work end-to-end with useful failure handling", "Consistently demonstrated complete workflows including important edge cases"]},
    {"id": "innovation", "name": "Innovation", "maximum": 15,
     "focus": "Meaningful distinctiveness and original engineering in context; global novelty is not assumed.",
     "anchors": ["No meaningful project-specific contribution demonstrated", "Minor adaptation with little problem-specific reasoning", "Useful adaptation with identifiable original work", "Distinctive, well-justified approach with substantial original engineering", "Exceptional, evidenced creative contribution addressing important constraints"]},
    {"id": "technical", "name": "Technical Implementation", "maximum": 15,
     "focus": "Correctness, appropriate architecture, maintainability, tests, defensive engineering and justified integration.",
     "anchors": ["Implementation demonstrably absent or fundamentally unsound", "Fragile implementation with major architectural or correctness gaps", "Reasonable implementation with meaningful unresolved weaknesses", "Strong coherent implementation with tests and justified trade-offs", "Exceptional rigor for a 48-hour prototype, verified across important technical risks"]},
    {"id": "presentation", "name": "Presentation & Demo", "maximum": 10,
     "focus": "Observed explanation, demonstration and defense; never infer speaking quality from README polish.",
     "anchors": ["Observed presentation fails to explain or demonstrate the solution", "Unclear explanation and fragmented demonstration", "Understandable explanation with gaps in demo or defense", "Clear structured demo and convincing answers grounded in implementation", "Exceptional concise explanation, transparent limitations and evidence-backed defense"]},
]
BY_ID = {item["id"]: item for item in CRITERIA}


def empty_scores():
    return [{"criterion": c["id"], "score": None, "reason": "Awaiting evidence and assessment.",
             "evidence_ids": [], "anchor": None} for c in CRITERIA]


def validate_scores(scores, evidence, require_complete=False):
    if not isinstance(scores, list) or len(scores) != len(CRITERIA):
        raise ValueError("Exactly six category assessments are required.")
    ids = [s.get("criterion") for s in scores if isinstance(s, dict)]
    if len(ids) != 6 or set(ids) != set(BY_ID):
        raise ValueError("Duplicate, missing or unknown criterion.")
    known = {e["id"]: e for e in evidence}
    for item in scores:
        score = item.get("score")
        refs = item.get("evidence_ids")
        if not isinstance(refs, list) or any(not isinstance(ref, str) or ref not in known for ref in refs):
            raise ValueError("Assessment references evidence outside this evaluation.")
        if not isinstance(item.get("reason"), str) or not item["reason"].strip():
            raise ValueError("Every assessment needs a reason.")
        if score is None:
            if require_complete:
                raise ValueError("All six criteria must be assessed before approval.")
            continue
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= BY_ID[item["criterion"]]["maximum"]:
            raise ValueError("Score is outside the official category range.")
        anchor = item.get("anchor")
        if type(anchor) is not int or anchor not in range(5):
            raise ValueError("Scored categories must cite an anchor from 0 to 4.")
        if not refs:
            raise ValueError("Scored categories must reference evidence.")
        if any(known[ref].get("status") != "observed" or known[ref].get("kind") == "claim" for ref in refs):
            raise ValueError("Scores must cite observed evidence, not participant claims.")
        for ref in refs:
            if item["criterion"] not in known[ref].get("categories", []):
                raise ValueError("Evidence must be assigned to the scored category.")
        required_kind = {"prototype": {"runtime", "witness"}, "presentation": {"presentation"}}.get(item["criterion"])
        if required_kind and not any(known[ref]["kind"] in required_kind for ref in refs):
            raise ValueError("Prototype and presentation scores require witnessed or execution evidence.")
    return scores


def score_total(scores):
    if len(scores) != 6 or any(s["score"] is None for s in scores):
        return None
    return round(sum(s["score"] for s in scores), 2)


def disagreements(first, second):
    result = []
    other = {s["criterion"]: s for s in second}
    for s in first:
        a, b = s["score"], other[s["criterion"]]["score"]
        if (a is None) != (b is None) or (a is not None and abs(a - b) > BY_ID[s["criterion"]]["maximum"] * .2):
            result.append(s["criterion"])
    return result

