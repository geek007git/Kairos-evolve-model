"""Static inspection and evidence collection; intentionally never executes sources."""

import ast
import json
from collections import Counter
from pathlib import Path

from .analysis import claim_evidence, extract_claims, injection_findings, static_metrics
from .rubric import RUBRIC_VERSION, empty_scores
from .snapshot import create_snapshot, redact
from .store import now, uid


def inspect_submission(submission, checkpoint, root, progress=lambda _: None):
    progress("Freezing repository into an inert source snapshot…")
    snapshot = create_snapshot(submission["source"], submission.get("ref", "main"), root)
    evidence, findings = [], []
    languages = Counter()
    for index, file in enumerate(snapshot["manifest"]):
        if file["status"] != "snapshotted":
            continue
        progress(f"Inspecting {file['path']}")
        path = Path(snapshot["root"]) / file["path"]
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        languages[path.suffix.lower() or path.name] += 1
        facts = []
        if path.suffix == ".py":
            try:
                tree = ast.parse(text)
                functions = [n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
                facts.append(f"Python syntax parsed; {len(functions)} function definitions. Syntax parsing does not verify behavior.")
            except (SyntaxError, ValueError, RecursionError) as exc:
                line = getattr(exc, "lineno", 1) or 1
                findings.append({"severity": "review", "path": file["path"], "line": line, "text": "Python syntax could not be parsed; verify the required interpreter and syntax."})
        if path.name == "package.json":
            try:
                package = json.loads(text)
                if isinstance(package, dict):
                    deps = package.get("dependencies", {})
                    scripts = package.get("scripts", {})
                    facts.append(f"Package manifest: {len(deps) if isinstance(deps, dict) else 0} declared runtime dependencies; script names: {', '.join(scripts) if isinstance(scripts, dict) else 'unrecognized'}. Scripts were not executed.")
            except (ValueError, TypeError):
                findings.append({"severity": "review", "path": file["path"], "line": 1, "text": "Package manifest is not valid JSON."})
        # Create evidence for the whole supported text, not just the beginning of a
        # file. AI input has a separate explicit budget and records all omissions.
        chunks = source_chunks(lines)
        categories = ["technical", "innovation"]
        if path.suffix.lower() in {".md", ".txt"}:
            categories += ["problem", "impact"]
        for chunk_index, (start, end, excerpt) in enumerate(chunks, 1):
            evidence.append({"id": f"src_{index + 1:05d}_{chunk_index:03d}", "kind": "source", "status": "observed", "categories": categories,
                             "path": file["path"], "start_line": start, "end_line": end,
                             "text": excerpt, "facts": facts if chunk_index == 1 else [],
                             "note": f"Frozen source lines {start}–{end} of {len(lines)}. No execution evidence. Documentation states participant claims; it does not validate their truth.", "created": now()})
        file["status"] = "static_scanned"
        file["excerpt_lines"] = sum(end - start + 1 for start, end, _ in chunks)
        file["long_lines_skipped"] = sum(len(line) > 5000 for line in lines)
    # Deterministic, non-executing analysis. Claims stay 'claimed' evidence; injection
    # notices and metrics inform a human and never produce or change a score.
    findings.extend(injection_findings(snapshot))
    evidence.extend(claim_evidence(extract_claims(snapshot)))
    metrics = static_metrics(snapshot)
    # The problem statement remains a claim, so cannot by itself justify a score.
    evidence.append({"id": "claim_problem", "kind": "claim", "status": "claimed", "categories": ["problem", "impact"],
                     "text": redact(submission["problem"]), "note": "Participant-provided problem statement; requires corroboration.", "created": now()})
    counts = Counter(f["status"] for f in snapshot["manifest"])
    report = {"id": uid("eval"), "submission_id": submission["id"], "created": now(), "checkpoint": checkpoint,
              "rubric_version": RUBRIC_VERSION, "snapshot": snapshot,
              "summary": {"file_counts": dict(counts), "languages": dict(languages), "metrics": metrics, "execution": "Not executed — use an isolated environment and attach witnessed evidence.",
                          "coverage_note": "Eligible text files were scanned for structural facts and divided into source-evidence chunks. Lines over 5,000 characters are omitted from excerpts and counted in the inventory. Pruned directories are not enumerated. Static scanning is not a complete semantic code review; a reviewer must verify important code paths and behavior."},
              "evidence": evidence, "findings": findings, "scores": empty_scores(), "ai_runs": [], "disagreements": [],
              "status": "Evidence ready · scoring pending"}
    progress("Static inspection complete. Scores await evidence-based assessment.")
    return report


def source_chunks(lines):
    result, chunk, size, start = [], [], 0, 1
    for number, line in enumerate(lines, 1):
        if len(line) > 5000:
            if chunk:
                result.append((start, number - 1, "\n".join(chunk)))
            chunk, size, start = [], 0, number + 1
            continue
        if chunk and (len(chunk) >= 80 or size + len(line) + 1 > 5000):
            result.append((start, number - 1, "\n".join(chunk)))
            chunk, size, start = [], 0, number
        chunk.append(line)
        size += len(line) + 1
    if chunk:
        result.append((start, len(lines), "\n".join(chunk)))
    return result


def add_observation(evaluation, *, kind, categories, text, actor, status="observed", path="", start_line=0, end_line=0):
    if kind not in {"witness", "runtime", "presentation", "source", "claim"}:
        raise ValueError("Unknown evidence kind.")
    from .rubric import BY_ID
    if not categories or any(c not in BY_ID for c in categories):
        raise ValueError("Select at least one valid category.")
    if not text.strip() or not actor.strip():
        raise ValueError("Evidence needs an observation and observer name.")
    if status not in {"observed", "claimed", "unverified"}:
        raise ValueError("Invalid evidence status.")
    if kind == "claim" and status == "observed":
        raise ValueError("Participant claims cannot be marked as observed evidence.")
    item = {"id": uid("ev"), "kind": kind, "status": status, "categories": categories,
            "text": redact(text), "observer": actor, "created": now(), "note": "Manually recorded evidence; observer is responsible for its accuracy."}
    if path:
        allowed = {m["path"]: m for m in evaluation["snapshot"]["manifest"] if m["status"] == "static_scanned"}
        if path not in allowed or not 1 <= start_line <= end_line <= allowed[path].get("lines", 0):
            raise ValueError("Source citation must refer to real lines in this frozen snapshot.")
        item.update(path=path, start_line=start_line, end_line=end_line)
    elif kind == "source":
        raise ValueError("Source evidence requires a valid file and line range.")
    evaluation["evidence"].append(item)
    # Existing AI scores were produced from an earlier evidence bundle. Retain runs but
    # invalidate the current proposal until it is regenerated or manually assessed.
    evaluation["scores"] = empty_scores()
    evaluation["status"] = "Evidence updated · reassessment required"
    return item

