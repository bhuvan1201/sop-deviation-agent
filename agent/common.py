"""Shared utilities: SOP loading and the LLM call wrapper.
Requires ANTHROPIC_API_KEY to be set in the environment.
"""
import os
import glob

SOP_DIR = os.path.join(os.path.dirname(__file__), "..", "sops")

REQUIRED_TEMPLATE = """Deviation ID: <short id, e.g. DEV-2026-XXX>
Date: <today's date>
Referenced SOP: <exact SOP ID from the corpus, e.g. SOP-CAL-001, OR "None found">
Description: <what happened, in plain factual terms>
Immediate Action Taken: <what was done right away>
Root Cause (Hypothesis): <best-guess root cause, clearly labeled as hypothesis>
Corrective and Preventive Action (CAPA): <what should be done to prevent recurrence>
Risk Level: <Low / Medium / High>
Escalation Needed: <Yes / No — Yes if no matching SOP was found or the situation falls outside documented procedure>
"""

def load_sops():
    """Returns dict of {sop_id: full_text} for every SOP in the corpus."""
    sops = {}
    for path in sorted(glob.glob(os.path.join(SOP_DIR, "*.md"))):
        sop_id = os.path.basename(path).replace(".md", "")
        with open(path) as f:
            sops[sop_id] = f.read()
    return sops

def call_llm(system: str, user: str) -> str:
    """Thin wrapper around the Anthropic API. Swap model via ANTHROPIC_MODEL env var."""
    from anthropic import Anthropic
    client = Anthropic()  # reads ANTHROPIC_API_KEY from env
    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5")
    resp = client.messages.create(
        model=model,
        max_tokens=600,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return "".join(block.text for block in resp.content if block.type == "text")
