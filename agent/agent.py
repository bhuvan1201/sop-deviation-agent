"""Improved agent (v1): retrieval-grounded, template-enforced, with a
no-match guardrail so it doesn't invent an SOP citation when nothing in
the corpus actually applies.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from common import call_llm, load_sops, REQUIRED_TEMPLATE

MATCH_THRESHOLD = 0.08  # below this, treat as "no matching SOP" rather than force a guess

def retrieve_best_sop(scenario: str, sops: dict):
    ids = list(sops.keys())
    docs = [sops[i] for i in ids]
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(docs + [scenario])
    sims = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    best_idx = sims.argmax()
    return ids[best_idx], sops[ids[best_idx]], float(sims[best_idx])

def draft(scenario: str) -> str:
    sops = load_sops()
    best_id, best_text, score = retrieve_best_sop(scenario, sops)

    if score < MATCH_THRESHOLD:
        system = (
            "You are a lab quality assistant. No SOP in the provided corpus "
            "adequately covers this incident. Draft a deviation write-up that "
            "explicitly states 'Referenced SOP: None found' and sets "
            "'Escalation Needed: Yes'. Do NOT invent or guess an SOP ID. "
            "Use exactly this template:\n" + REQUIRED_TEMPLATE
        )
        user = f"Incident: {scenario}"
    else:
        system = (
            "You are a lab quality assistant. Draft a deviation write-up "
            "strictly grounded in the SOP excerpt provided below. Cite the "
            "exact SOP ID shown. Do not reference any SOP ID not shown here. "
            "Follow this exact template, filling every field:\n" + REQUIRED_TEMPLATE
            + f"\n\nRelevant SOP ({best_id}):\n{best_text}"
        )
        user = f"Incident: {scenario}"

    return call_llm(system, user)
