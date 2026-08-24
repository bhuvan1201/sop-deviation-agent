# SOP Deviation Write-Up Agent

An agent that reads unstructured SOP documents and drafts a structured deviation
write-up for a lab-ops style incident — grounded in the correct SOP, with a guardrail
against citing an SOP that doesn't actually apply.

## Why this exists

Built to test a specific claim: that you can design the eval *before* the agent,
and use it to prove an architecture change (retrieval grounding + a no-hallucination
guardrail) actually improves reliability, not just vibes. The git history reflects
the real build order:

1. `sops/` + `eval/eval_cases.json` + `eval/run_eval.py` — the SOP corpus and the
   eval, written and committed first, before any agent code existed.
2. `agent/baseline_agent.py` — a naive single-shot prompt, no retrieval, no
   enforced template. This establishes the launch pass rate.
3. `agent/agent.py` — adds TF-IDF retrieval over the SOP corpus, a strict output
   template, and an explicit guardrail: if nothing in the corpus is a good match,
   the agent says so and flags for escalation instead of inventing an SOP citation.

## The eval

10 hand-written incident scenarios in `eval/eval_cases.json`, covering the three
SOPs in the corpus plus two "trap" cases where no SOP actually applies. Scoring is
rule-based (regex checks against the required output fields), not an LLM judge —
so the pass rate is reproducible and the failure mode is inspectable, not a black box.

A case passes only if **all** structural fields are present AND the SOP citation
(or correctly-flagged absence of one) is right. That second part is the whole point:
it's easy to get a model to produce well-formatted text, harder to get it to admit
"I don't have a matching procedure for this" instead of guessing.

## Running it

```bash
pip install -r requirements.txt
cp .env.example .env   # then fill in your own ANTHROPIC_API_KEY
export $(cat .env | xargs)

python eval/run_eval.py baseline    # launch pass rate
python eval/run_eval.py improved    # current pass rate
```

Each run writes full per-case output to `results/<name>_results.json` — useful for
seeing exactly which structural check or SOP-citation check failed on any given case.

## Results

| Version | Pass rate |
|---|---|
| baseline (v0) | _run it and fill in_ |
| improved (v1) | _run it and fill in_ |

(Intentionally left blank here — filled in from an actual run, not estimated.)

## What this doesn't cover yet

- No real SOP corpus (these three are synthetic, written for this exercise).
- No human-in-the-loop review step in the loop itself (the guardrail flags for
  escalation but there's no actual routing to a person).
- No observability/tracing beyond the eval harness's own logging.
- Single-turn only — a real deployment would likely want a follow-up turn to ask
  clarifying questions on ambiguous cases rather than drafting from one shot.
