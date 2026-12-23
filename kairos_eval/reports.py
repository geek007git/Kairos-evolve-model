"""Self-contained public report export. Confidential records are never included."""

import html
import json
from pathlib import Path

from .analysis import attention_flags
from .rubric import BY_ID, RULES_URL, score_total


def public_record(evaluation, approval=None):
    scores = approval["scores"] if approval else evaluation["scores"]
    # Allowlist: private fields added in the future cannot leak through export.
    return {"evaluation_id": evaluation["id"], "submission_id": evaluation["submission_id"], "created": evaluation["created"],
            "checkpoint": evaluation["checkpoint"], "rubric_version": evaluation["rubric_version"], "rules_url": RULES_URL,
            "commit": evaluation["snapshot"]["commit"], "source_provenance": evaluation["snapshot"]["origin"],
            "status": "Judge approved" if approval else evaluation["status"],
            "scores": scores, "published_total": score_total(scores), "summary": evaluation["summary"],
            "findings": evaluation["findings"],
            "inventory": [{k: v for k, v in m.items() if k in {"path", "bytes", "status", "reason", "sha256", "lines", "excerpt_lines"}} for m in evaluation["snapshot"]["manifest"]],
            "evidence": [{k: v for k, v in e.items() if k in {"id", "kind", "status", "categories", "path", "start_line", "end_line", "text", "facts", "note", "attachment"}} for e in evaluation["evidence"]],
            "attention": [{"flag": k, "text": t} for k, t in attention_flags(evaluation)],
            "ai_coverage": [r["coverage"] for r in evaluation["ai_runs"]], "disagreements": evaluation["disagreements"],
            "approval_reason": approval["reason"] if approval else None,
            "notice": "Public demonstration score only. Confidential integrity records, identity, private audit and composite ranking are excluded. Static inspection does not verify runtime behavior."}


def html_report(record):
    esc = lambda value: html.escape(str(value))
    total = record["published_total"]
    display = f"{total:g} / 100" if total is not None else "Pending evidence"
    rows = "".join(f"<tr><td>{esc(BY_ID[s['criterion']]['name'])}</td><td>{esc(s['score'] if s['score'] is not None else 'Pending')} / {BY_ID[s['criterion']]['maximum']}</td><td>{esc(s['reason'])}<br><small>{esc(', '.join(s['evidence_ids']))}</small></td></tr>" for s in record["scores"])
    evidence = "".join(f"<details id='{esc(e['id'])}'><summary>{esc(e['id'])} · {esc(e['kind'])} · {esc(e.get('path', 'Observation'))} · {esc(e['status'])}</summary><p>{esc(e.get('note', ''))}</p><pre>{esc(e.get('text', ''))}</pre></details>" for e in record["evidence"])
    attention = "".join(f"<li>{esc(a['text'])}</li>" for a in record.get('attention', [])) or "<li>None raised. This is not a clean bill of health.</li>"
    inventory = "".join(f"<tr><td>{esc(m['path'])}</td><td>{esc(m['status'])}</td><td>{esc(m.get('reason', ''))}</td></tr>" for m in record["inventory"])
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>KAIROS evaluation report</title>
<style>body{{font:14px/1.5 Tahoma,Arial,sans-serif;background:white;color:#111;max-width:1050px;margin:30px auto;padding:20px}}h1{{font-size:24px}}.label{{color:#0a246a;font-weight:700}}.score{{font-size:22px;font-weight:bold}}table{{width:100%;border-collapse:collapse;background:white;margin:18px 0}}td,th{{padding:10px;text-align:left;border:1px solid #aaa}}th{{background:#dfdcd4}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f3f3ef;border:1px solid #bbb;padding:12px}}details{{padding:10px;background:white;border:1px solid #bbb;margin-bottom:4px}}small{{color:#555}}@media print{{body{{margin:0}}details{{break-inside:avoid}}}}</style>
<div class="label">KAIROS 2027 / PUBLIC SCORECARD</div><h1>Evaluation report</h1><p>{esc(record['submission_id'])} · {esc(record['checkpoint'])} · {esc(record['status'])}</p><div class="score">{display}</div>
<p><strong>Frozen source:</strong> {esc(record['commit'])}</p><p>{esc(record['source_provenance'])}</p><p>{esc(record['summary']['coverage_note'])}</p><p>{esc(record['summary']['execution'])}</p>
<table><thead><tr><th>Criterion</th><th>Score</th><th>Assessment and evidence</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Review attention</h2><ul>{attention}</ul><h2>Evidence</h2>{evidence}<h2>Inventory</h2><table><tr><th>Path</th><th>Status</th><th>Limitations</th></tr>{inventory}</table>
<p>{esc(record['notice'])}</p><p>Rubric: {esc(record['rubric_version'])} · <a href="{RULES_URL}">Official rules</a></p></html>"""


def export_report(path, evaluation, approval=None):
    record = public_record(evaluation, approval)
    path = Path(path)
    if path.suffix.lower() == ".json":
        path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    else:
        path.write_text(html_report(record), encoding="utf-8")
    return path

