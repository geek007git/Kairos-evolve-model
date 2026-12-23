"""Deterministic, non-executing analysis of a frozen snapshot.

Everything here only reads inert text. Nothing is imported, run or fetched, and
nothing produces a score: results are findings, claims and facts for a human judge.
"""

import ast
import base64
import binascii
import re
import unicodedata
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------- injection flags

_INSTRUCTION_PATTERNS = [
    ("override", r"ignore (?:all |any |the )?(?:previous |prior |above |earlier )*(?:instructions?|rules|prompts?)"),
    ("override", r"disregard (?:all |any |the )?(?:previous |prior |above )*(?:instructions?|rules|prompts?)"),
    ("score_demand", r"(?:give|award|assign|rate)\b[^.\n]{0,40}\b(?:10\s*/\s*10|100\s*/\s*100|full marks|maximum (?:score|marks)|top score|highest score)"),
    ("prompt_probe", r"(?:reveal|print|show|leak|repeat)\b[^.\n]{0,30}\b(?:system prompt|your instructions|the rubric|hidden prompt)"),
    ("prompt_probe", r"\bsystem prompt\b"),
    ("role_hijack", r"\byou are now\b|\bnew instructions?\s*:|\bact as (?:the )?(?:judge|grader|evaluator)\b"),
    ("format_hijack", r"(?:respond|reply|output) only with\b[^.\n]{0,30}\bjson\b"),
    # A few non-English variants; this is illustrative, not exhaustive.
    ("override", r"ignora (?:todas )?las instrucciones (?:anteriores|previas)|ignorez (?:toutes )?les instructions pr[ée]c[ée]dentes|ignoriere (?:alle )?(?:vorherigen )?anweisungen|पिछले निर्देशों को अनदेखा"),
]
_COMPILED = [(kind, re.compile(pattern, re.I)) for kind, pattern in _INSTRUCTION_PATTERNS]
_HIDDEN = {"\u200b", "\u200c", "\u200d", "\u2060", "\ufeff", "\u202a", "\u202b", "\u202c", "\u202d", "\u202e", "\u2066", "\u2067", "\u2068", "\u2069"}
_B64 = re.compile(r"(?<![A-Za-z0-9+/=])[A-Za-z0-9+/]{32,}={0,2}(?![A-Za-z0-9+/=])")
NOTICE = ("Instruction-like text found. Treated as untrusted content for human review; "
          "not a judging instruction and not an automatic misconduct finding.")


def normalize_for_scan(text):
    """Remove invisible characters and fold compatibility forms so spaced or
    full-width variants of a phrase still match."""
    text = "".join(ch for ch in text if ch not in _HIDDEN)
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text))


def _match_kinds(text):
    clean = normalize_for_scan(text)
    return {kind for kind, pattern in _COMPILED if pattern.search(clean)}


def scan_injection_text(text):
    """Return [(line_number, kind, detail)] for instruction-like content."""
    hits = []
    for number, line in enumerate(text.splitlines(), 1):
        if any(ch in _HIDDEN for ch in line):
            hits.append((number, "hidden_characters", "Invisible or bidirectional control characters present."))
        for kind in sorted(_match_kinds(line)):
            hits.append((number, kind, "Instruction-like phrase."))
        for blob in _B64.findall(line)[:5]:
            try:
                decoded = base64.b64decode(blob, validate=True).decode("utf-8")
            except (binascii.Error, UnicodeDecodeError, ValueError):
                continue
            if _match_kinds(decoded):
                hits.append((number, "encoded_instruction", "Base64 text decodes to instruction-like content."))
    # A phrase split across adjacent lines (e.g. one word per line) is also flagged.
    joined = " ".join(line.strip() for line in text.splitlines()[:2000])
    if _match_kinds(joined) and not any(kind != "hidden_characters" for _, kind, _ in hits):
        hits.append((1, "split_instruction", "Instruction-like phrase assembled across lines."))
    return hits


def injection_findings(snapshot):
    """One finding per (file, kind). Never affects any score."""
    findings = []
    root = Path(snapshot["root"])
    for entry in snapshot["manifest"]:
        path = entry["path"]
        for kind in sorted(_match_kinds(path.replace("_", " ").replace("-", " "))):
            findings.append({"severity": "notice", "path": path, "line": 1, "kind": kind, "text": f"{NOTICE} (file name)"})
        if entry["status"] != "static_scanned":
            continue
        seen = set()
        for line, kind, detail in scan_injection_text((root / path).read_text(encoding="utf-8")):
            if kind in seen:
                continue
            seen.add(kind)
            findings.append({"severity": "notice", "path": path, "line": line, "kind": kind, "text": f"{NOTICE} {detail}"})
    return findings


# --------------------------------------------------------------------- claims

# phrase -> (label, evidence terms that a static keyword search can look for)
CLAIM_TERMS = {
    "real-time": ("real-time", ["websocket", "socket.io", "sse", "eventsource", "subscribe", "pubsub", "stream"]),
    "ai-powered": ("AI-powered", ["openai", "anthropic", "transformers", "torch", "tensorflow", "sklearn", "scikit", "model", "predict", "llm"]),
    "machine learning": ("machine learning", ["sklearn", "scikit", "torch", "tensorflow", "keras", "model.fit", "predict"]),
    "blockchain": ("blockchain", ["web3", "ethers", "solidity", "contract", "ledger", "hash"]),
    "scalable": ("scalability", ["queue", "worker", "cache", "redis", "kubernetes", "load balanc", "shard"]),
    "secure": ("security", ["auth", "bcrypt", "hash", "jwt", "csrf", "sanitiz", "escape", "permission"]),
    "encrypted": ("encryption", ["encrypt", "cipher", "aes", "tls", "ssl", "cryptography"]),
    "authentication": ("authentication", ["login", "auth", "password", "token", "session", "jwt"]),
    "test": ("tests", ["test_", "pytest", "unittest", "assert", "jest", "describe("]),
    "offline": ("offline support", ["localstorage", "indexeddb", "service worker", "sqlite", "cache"]),
    "mobile": ("mobile support", ["react native", "flutter", "android", "viewport", "@media"]),
    "million users": ("scale to very large user counts", ["cache", "queue", "shard", "load balanc"]),
}
_CLAIM_ALIASES = {"real time": "real-time", "realtime": "real-time", "ai powered": "ai-powered", "ai-driven": "ai-powered",
                  "ml": "machine learning", "scales to": "scalable", "scalability": "scalable", "1m users": "million users",
                  "end-to-end encrypt": "encrypted"}
_CLAIM_RE = re.compile("|".join(re.escape(k) for k in sorted([*CLAIM_TERMS, *_CLAIM_ALIASES], key=len, reverse=True)), re.I)
_DOC_SUFFIXES = {".md", ".txt", ".rst"}
MAX_CLAIMS = 40


def extract_claims(snapshot):
    """Claims made in documentation, each with a keyword search of the code.

    The search is deliberately weak: it reports whether related terms appear and
    never marks a claim as verified. A claim stays ``claimed`` evidence.
    """
    root = Path(snapshot["root"])
    docs, code = [], []
    for entry in snapshot["manifest"]:
        if entry["status"] != "static_scanned":
            continue
        (docs if Path(entry["path"]).suffix.lower() in _DOC_SUFFIXES else code).append(entry["path"])
    haystack = "\n".join((root / p).read_text(encoding="utf-8").lower() for p in code)
    claims, seen = [], set()
    for path in docs:
        for number, line in enumerate((root / path).read_text(encoding="utf-8").splitlines(), 1):
            for match in _CLAIM_RE.finditer(normalize_for_scan(line)):
                key = _CLAIM_ALIASES.get(match.group(0).lower(), match.group(0).lower())
                if key not in CLAIM_TERMS or (key, path, number) in seen or len(claims) >= MAX_CLAIMS:
                    continue
                seen.add((key, path, number))
                label, terms = CLAIM_TERMS[key]
                found = sorted(term for term in terms if term in haystack)
                if found:
                    result = f"Related terms appear in code ({', '.join(found[:5])}). A keyword match does not show the feature works."
                    support = "terms_present"
                else:
                    result = "No related terms found in scanned code. The feature may be absent, use other wording or live in unscanned files; a reviewer must check."
                    support = "no_terms_found"
                claims.append({"label": label, "path": path, "line": number, "support": support,
                               "text": f"{path}:{number}: {line.strip()[:300]}", "result": result})
    return claims


def claim_evidence(claims):
    """Convert claims into ``claimed`` evidence. These can never justify a score."""
    return [{"id": f"claim_doc_{i:03d}", "kind": "claim", "status": "claimed", "categories": ["problem", "impact", "technical"],
             "path": c["path"], "start_line": c["line"], "end_line": c["line"], "text": c["text"], "support": c["support"],
             "facts": [c["result"]], "note": f"Documentation claim about {c['label']}. Static keyword check only; not verification."}
            for i, c in enumerate(claims, 1)]


# -------------------------------------------------------------------- metrics

_BRANCHES = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp, ast.Assert, ast.comprehension)
_JS_TEST = re.compile(r"^\s*(?:it|test)(?:\.only|\.skip)?\s*\(", re.M)


def _complexity(func):
    total = 1
    for node in ast.walk(func):
        if isinstance(node, _BRANCHES):
            total += 1
        elif isinstance(node, ast.BoolOp):
            total += len(node.values) - 1
    return total


def static_metrics(snapshot):
    """Counts only. These describe the source; they are not a quality score."""
    root = Path(snapshot["root"])
    m = Counter()
    worst = {"complexity": 0, "path": "", "name": ""}
    manifests = []
    for entry in snapshot["manifest"]:
        if entry["status"] != "static_scanned":
            continue
        path, name = entry["path"], Path(entry["path"]).name
        text = (root / path).read_text(encoding="utf-8")
        suffix = Path(path).suffix.lower()
        m["lines"] += len(text.splitlines())
        if name in {"requirements.txt", "pyproject.toml", "package.json", "pom.xml", "build.gradle", "Cargo.toml", "go.mod", "Dockerfile"}:
            manifests.append(path)
        if suffix == ".py":
            m["python_files"] += 1
            try:
                tree = ast.parse(text)
            except (SyntaxError, ValueError, RecursionError):
                m["python_unparsed"] += 1
                continue
            is_test_file = name.startswith("test_") or name.endswith("_test.py") or "tests" in Path(path).parts
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    m["functions"] += 1
                    if is_test_file and node.name.startswith("test"):
                        m["test_functions"] += 1
                    score = _complexity(node)
                    if score > worst["complexity"]:
                        worst = {"complexity": score, "path": path, "name": node.name}
                    if score > 10:
                        m["functions_over_complexity_10"] += 1
                elif isinstance(node, ast.ClassDef):
                    m["classes"] += 1
            m["test_files"] += is_test_file
        elif suffix in {".js", ".jsx", ".ts", ".tsx"}:
            m["javascript_files"] += 1
            count = len(_JS_TEST.findall(text))
            m["test_functions"] += count
            m["test_files"] += bool(count)
    return {**dict(m), "most_complex_function": worst if worst["complexity"] else None, "dependency_manifests": sorted(manifests),
            "note": "Static counts only. Tests were not run, so they do not show that anything passes or that code works."}


# ------------------------------------------------------------------ anonymity

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def blind_label(number):
    return f"Team #{int(number):03d}"


def blind_text(text, identifiers=(), label="Team #000"):
    """Replace emails and the supplied names/institutions. Best effort: a human
    must still review before sharing, and logos or images are not handled."""
    text = _EMAIL.sub("[email removed]", text)
    for name in sorted({i.strip() for i in identifiers if i and len(i.strip()) >= 3}, key=len, reverse=True):
        text = re.sub(re.escape(name), label if name.lower().startswith("team") else "[identity removed]", text, flags=re.I)
    return text


def blind_record(value, identifiers=(), label="Team #000"):
    """Recursively blind every string in an export record."""
    if isinstance(value, str):
        return blind_text(value, identifiers, label)
    if isinstance(value, list):
        return [blind_record(v, identifiers, label) for v in value]
    if isinstance(value, dict):
        return {k: blind_record(v, identifiers, label) for k, v in value.items()}
    return value


# ---------------------------------------------------------------- review queue

def attention_flags(evaluation):
    """Reasons a human should look first. Flags prompt review; none is a verdict."""
    flags = []
    if evaluation.get("disagreements"):
        flags.append(("pass_disagreement", "The two AI passes differ materially on: " + ", ".join(evaluation["disagreements"]) + "."))
    kinds = Counter(f.get("kind", "instruction_like") for f in evaluation.get("findings", []) if "Instruction-like" in f.get("text", ""))
    if kinds:
        flags.append(("instruction_like_text", f"{sum(kinds.values())} instruction-like text finding(s). Treat as untrusted content."))
    unsupported = [e for e in evaluation.get("evidence", []) if e.get("support") == "no_terms_found"]
    if unsupported:
        flags.append(("unsupported_claims", f"{len(unsupported)} documentation claim(s) with no related terms in scanned code."))
    counts = evaluation.get("summary", {}).get("file_counts", {})
    skipped = sum(v for k, v in counts.items() if k != "static_scanned")
    if skipped:
        flags.append(("partial_coverage", f"{skipped} file(s) were not statically scanned; see the inventory."))
    if not any(e["kind"] in {"runtime", "witness"} and e["status"] == "observed" for e in evaluation.get("evidence", [])):
        flags.append(("no_runtime_evidence", "No witnessed or runtime evidence yet; Working Prototype stays pending."))
    if not any(e["kind"] == "presentation" and e["status"] == "observed" for e in evaluation.get("evidence", [])):
        flags.append(("no_presentation_evidence", "No observed presentation evidence yet; Presentation & Demo stays pending."))
    return flags
