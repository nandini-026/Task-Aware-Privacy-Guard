
import streamlit as st
from interface import render_interface
from pipeline import analyse_text as run_pipeline


st.set_page_config(
    page_title="Task-Aware Privacy Guard",
    page_icon="🔒",
    layout="wide"
)


def analyse_text(text, task):
    """Run the actual hybrid privacy-protection pipeline."""

    result = run_pipeline(text, task)

    entities = result["entities"]
    decisions = []

    for item in result["decisions"]:
        decision = item.get("action", "MASK")

        decisions.append({
            **item,
            "decision": "Retained" if decision == "RETAIN" else "Protected",
            "reason": item.get("reason", "Task relevance analysis completed.")
        })

    raw_verification = result["verification"]

    verification = {
    "status": (
        "Passed"
        if raw_verification["verification_status"]
        == "NO_DETECTABLE_RESIDUAL_PII"
        else "Failed"
    ),
    "message": (
        f"Verification completed. "
        f"{raw_verification['intentionally_retained_count']} "
        f"intentionally retained entities; "
        f"{raw_verification['residual_count']} "
        f"residual entities detected."
    ),
    "residual_entities": raw_verification["residual_entities"],
    "intentionally_retained_count":
        raw_verification["intentionally_retained_count"]
}

    return (
        result["original_text"],
        entities,
        decisions,
        result["protected_text"],
        verification
    )


render_interface(analyse_text)
