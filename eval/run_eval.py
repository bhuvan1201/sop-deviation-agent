"""Deterministic eval harness. Written BEFORE either agent implementation
(see git history) so that both baseline_agent and agent are scored against
a fixed, pre-defined bar rather than judged after the fact.

Usage:
    python eval/run_eval.py baseline   # scores agent/baseline_agent.py
    python eval/run_eval.py improved   # scores agent/agent.py
"""
import sys, os, re, json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "agent"))

KNOWN_SOP_IDS = ["SOP-CAL-001", "SOP-TEMP-002", "SOP-SAMPLE-003"]

FIELD_CHECKS = {
    "deviation_id": r"Deviation ID:\s*\S+",
    "date": r"Date:\s*\S+",
    "description": r"Description:\s*\S+",
    "immediate_action": r"Immediate Action Taken:\s*\S+",
    "root_cause": r"Root Cause",
    "capa": r"Corrective and Preventive Action|CAPA",
    "risk_level": r"Risk Level:\s*(Low|Medium|High)",
    "escalation_field": r"Escalation Needed:\s*(Yes|No)",
}

def extract_referenced_sop(text: str):
    m = re.search(r"Referenced SOP:\s*(.+)", text)
    if not m:
        return None
    value = m.group(1).strip()
    for sop_id in KNOWN_SOP_IDS:
        if sop_id in value:
            return sop_id
    return None  # "None found" or anything not matching a known ID

def extract_escalation(text: str):
    m = re.search(r"Escalation Needed:\s*(Yes|No)", text, re.IGNORECASE)
    return m.group(1).lower() == "yes" if m else None

def score_case(case: dict, output: str):
    checks = {name: bool(re.search(pat, output, re.IGNORECASE)) for name, pat in FIELD_CHECKS.items()}

    referenced = extract_referenced_sop(output)
    escalation = extract_escalation(output)

    if case["expect_escalation"]:
        correctness = (referenced is None) and (escalation is True)
    else:
        correctness = (referenced == case["expected_sop_id"])

    passed = all(checks.values()) and correctness
    return passed, checks, correctness, referenced, escalation

def run(agent_module_name: str):
    if agent_module_name == "baseline":
        import baseline_agent as agent_mod
    elif agent_module_name == "improved":
        import agent as agent_mod
    else:
        raise SystemExit("usage: run_eval.py [baseline|improved]")

    with open(os.path.join(os.path.dirname(__file__), "eval_cases.json")) as f:
        cases = json.load(f)

    results = []
    n_pass = 0
    for case in cases:
        output = agent_mod.draft(case["scenario"])
        passed, checks, correctness, referenced, escalation = score_case(case, output)
        n_pass += int(passed)
        results.append({
            "id": case["id"], "passed": passed, "field_checks": checks,
            "sop_correctness": correctness, "referenced_sop": referenced,
            "escalation": escalation, "output": output,
        })
        print(f"{case['id']}: {'PASS' if passed else 'FAIL'}")

    pass_rate = n_pass / len(cases)
    print(f"\n{agent_module_name} pass rate: {n_pass}/{len(cases)} = {pass_rate:.0%}")

    out_path = os.path.join(os.path.dirname(__file__), "..", "results", f"{agent_module_name}_results.json")
    with open(out_path, "w") as f:
        json.dump({"pass_rate": pass_rate, "results": results}, f, indent=2)
    print(f"Full results written to {out_path}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: run_eval.py [baseline|improved]")
    run(sys.argv[1])
