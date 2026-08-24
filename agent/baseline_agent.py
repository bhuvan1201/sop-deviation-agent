"""Baseline agent (v0): no retrieval, no grounding, no enforced template.
This is the naive "just ask the LLM" version used to establish the launch
pass rate before any retrieval/guardrail work was added.
"""
from common import call_llm, REQUIRED_TEMPLATE

SYSTEM = (
    "You are a lab quality assistant. Draft a deviation write-up for the "
    "described incident. Use this rough template if helpful:\n" + REQUIRED_TEMPLATE
)

def draft(scenario: str) -> str:
    return call_llm(SYSTEM, f"Incident: {scenario}\n\nDraft the deviation write-up.")
