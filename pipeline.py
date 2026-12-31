
"""
Task-Aware Privacy Guard
Module: End-to-End Pipeline

Connects detection, relevance analysis,
selective protection and residual verification.
"""

from pii_detector import detect_pii
from hybrid_relevance import analyze_hybrid_relevance
from privacy_protection import protect_text
from verification import verify_protected_text


def analyse_text(text, task):

    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    if not isinstance(task, str):
        raise TypeError("Task description must be a string.")

    if not text.strip():
        raise ValueError("Input text cannot be empty.")

    # 1. Detect sensitive entities
    entities = detect_pii(text)

    # 2. Analyse task relevance
    decisions = analyze_hybrid_relevance(task, entities)

    # 3. Apply selective protection
    protected_text = protect_text(text, decisions)

    # 4. Verify protected output
    verification = verify_protected_text(
        protected_text,
        detect_pii,
        decisions
    )

    return {
        "original_text": text,
        "entities": entities,
        "decisions": decisions,
        "protected_text": protected_text,
        "verification": verification
    }
