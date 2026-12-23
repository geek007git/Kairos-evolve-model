"""Limited deterministic policy checks. A green result is NOT full compliance."""
from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

EXPECTED_RULES = {f"KAI-{number:03d}" for number in range(1, 17)}
REQUIRED_DOCS = ["AGENTS.md", "AI_DLC.md", "docs/AI_TASK_PROMPT.md", "docs/templates/change_request.md", "docs/templates/compliance_review.md"]
BANNED_IMPORTS = {"subprocess", "ctypes", "runpy"}
DIRECT_NETWORK_IMPORTS = {"requests", "httpx", "aiohttp", "socket", "http.client"}
HOST_APIS = {"eval", "exec", "__import__", "builtins.eval", "builtins.exec", "builtins.__import__", "os.system", "os.popen", "os.startfile", "os.spawnl", "os.spawnle", "os.spawnlp", "os.spawnlpe", "os.spawnv", "os.spawnve", "os.spawnvp", "os.spawnvpe", "os.execv", "os.execve", "os.execl", "os.execlp", "os.execvp", "os.execvpe", "importlib.import_module"}


def _constant(tree, name):
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == name for target in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(f"Missing literal constant: {name}")


def _inside(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError("A policy path points outside this repository.")
    return path


def _call_name(node, aliases):
    if isinstance(node, ast.Name):
        return aliases.get(node.id, node.id)
    if isinstance(node, ast.Attribute):
        base = _call_name(node.value, aliases)
        return f"{base}.{node.attr}" if base else ""
    return ""


def inspect_boundaries(path, allowed_hosts):
    """Static guardrails, not exhaustive execution/network security analysis."""
    failures = []
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    aliases = {}
    for node in ast.walk(tree):
        modules = []
        if isinstance(node, ast.Import):
            for item in node.names:
                aliases[item.asname or item.name.split(".")[0]] = item.name if item.asname else item.name.split(".")[0]
                modules.append(item.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            modules.append(module)
            for item in node.names:
                aliases[item.asname or item.name] = f"{module}.{item.name}"
        for module in modules:
            if module.split(".")[0] in BANNED_IMPORTS or any(module == value or module.startswith(value + ".") for value in DIRECT_NETWORK_IMPORTS):
                failures.append(f"{path.name}:{node.lineno}: restricted production import {module}")
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _call_name(node.func, aliases)
        if name in HOST_APIS or name.startswith("subprocess.") or name.startswith("ctypes.") or name.startswith("runpy."):
            failures.append(f"{path.name}:{node.lineno}: restricted execution API {name}")
        if path.name != "network.py" and name.startswith("urllib.request."):
            failures.append(f"{path.name}:{node.lineno}: network calls must use the validated network gateway")
        for keyword in node.keywords:
            if keyword.arg != "hosts":
                continue
            try:
                hosts = ast.literal_eval(keyword.value)
            except (ValueError, TypeError):
                failures.append(f"{path.name}:{node.lineno}: hosts must be an explicit reviewed set")
                continue
            if not isinstance(hosts, (set, list, tuple)) or not hosts or any(not isinstance(host, str) or host not in allowed_hosts for host in hosts):
                failures.append(f"{path.name}:{node.lineno}: unapproved network host")
    return failures


def check(root):
    root = Path(root).resolve()
    results = []

    def record(name, fn):
        try:
            fn()
        except (ValueError, OSError, SyntaxError, KeyError, TypeError, AttributeError) as exc:
            results.append({"check": name, "status": "FAIL", "detail": str(exc)})
        else:
            results.append({"check": name, "status": "PASS", "detail": "Limited automated check passed"})

    def docs_check():
        for relative in REQUIRED_DOCS:
            if not _inside(root, relative).read_text(encoding="utf-8").strip():
                raise ValueError(f"Empty required instruction file: {relative}")
        agents = (root / "AGENTS.md").read_text(encoding="utf-8")
        if "AI_DLC.md" not in agents or "policy/evaluation_contract.json" not in agents:
            raise ValueError("AGENTS.md must direct contributors to the policy and contract.")
        policy_ids = set(re.findall(r"^### (KAI-\d{3})\b", (root / "AI_DLC.md").read_text(encoding="utf-8"), re.M))
        if policy_ids != EXPECTED_RULES:
            raise ValueError("The master rulebook must contain all 16 expected rule IDs.")
    record("instruction_documents", docs_check)

    try:
        contract = json.loads((root / "policy/evaluation_contract.json").read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        results.append({"check": "contract", "status": "FAIL", "detail": str(exc)})
        return {"status": "FAIL", "checks": results, "manual_review_required": True}

    def manifest_check():
        rules = contract["rules"]
        ids = [rule["id"] for rule in rules]
        if len(ids) != len(set(ids)) or set(ids) != EXPECTED_RULES:
            raise ValueError("Contract contains missing, duplicated or unexpected rule IDs.")
        for rule in rules:
            if rule.get("gate") != "release_blocker" or not rule.get("reviewer") or not rule.get("manual_evidence") or not isinstance(rule.get("tests"), list):
                raise ValueError(f"Incomplete verification/reviewer mapping for {rule['id']}.")
        hosts = contract["approved_network_hosts"]
        if not isinstance(hosts, list) or not hosts or not all(isinstance(host, str) and re.fullmatch(r"[a-z0-9.-]+", host) for host in hosts):
            raise ValueError("Invalid approved network host list.")
    record("rule_verification_mapping", manifest_check)

    def rubric_check():
        tree = ast.parse((root / "kairos_eval/rubric.py").read_text(encoding="utf-8"))
        criteria = _constant(tree, "CRITERIA")
        actual = {criterion["id"]: criterion["maximum"] for criterion in criteria}
        expected = contract["rubric"]
        if len(criteria) != 6 or len(actual) != 6 or actual != expected["criteria"] or sum(actual.values()) != expected["public_total"]:
            raise ValueError("Production rubric differs from the approved scoring contract.")
        if _constant(tree, "RUBRIC_VERSION") != expected["version"]:
            raise ValueError("Production and contract rubric versions differ.")
    record("official_rubric", rubric_check)

    def test_refs_check():
        for rule in contract["rules"]:
            for reference in rule["tests"]:
                parts = reference.split("::")
                if len(parts) != 2 or not parts[0].startswith("tests/") or not parts[1].startswith("test_"):
                    raise ValueError(f"Invalid test reference for {rule['id']}.")
                tree = ast.parse(_inside(root, parts[0]).read_text(encoding="utf-8"))
                target = next((node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == parts[1]), None)
                if target is None:
                    raise ValueError(f"Missing regression test for {rule['id']}: {reference}")
                for decorator in target.decorator_list:
                    name = decorator.func if isinstance(decorator, ast.Call) else decorator
                    marker = name.attr if isinstance(name, ast.Attribute) else name.id if isinstance(name, ast.Name) else ""
                    if marker in {"skip", "skipif", "xfail"}:
                        raise ValueError(f"Required regression test is disabled or expected to fail: {reference}")
    record("regression_test_references", test_refs_check)

    def boundary_check():
        failures = []
        files = sorted((root / "kairos_eval").rglob("*.py"))
        if not files:
            raise ValueError("No production source files found.")
        for path in files:
            failures.extend(inspect_boundaries(path, set(contract["approved_network_hosts"])))
        if failures:
            raise ValueError("; ".join(failures))
    record("limited_execution_network_boundaries", boundary_check)

    def workflow_check():
        text = (root / ".github/workflows/quality.yml").read_text(encoding="utf-8")
        if "kairos-policy-and-tests" not in text or "python tools/check_policy.py" not in text or "python -m pytest" not in text:
            raise ValueError("CI workflow must invoke the policy checker and regression suite.")
        if "pull_request_target" in text:
            raise ValueError("Do not run contributor code under pull_request_target.")
    record("ci_wiring_presence", workflow_check)

    return {"status": "FAIL" if any(item["status"] == "FAIL" for item in results) else "AUTO_CHECKS_PASSED",
            "checks": results, "manual_review_required": True,
            "manual_rules": [{"id": rule["id"], "reviewer": rule["reviewer"], "evidence_needed": rule["manual_evidence"]} for rule in contract["rules"]],
            "notice": "This checks selected local invariants, not complete compliance, fairness, live behavior, protected-branch settings or human approval."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--json", action="store_true", help="Print a structured local check report")
    args = parser.parse_args()
    report = check(args.root)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for result in report["checks"]:
            print(f"[{result['status']}] {result['check']}: {result['detail']}")
        print("\n" + report["status"])
        print("Independent human compliance review is still required. No acceptance or fairness claim is made.")
    return 1 if report["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())

