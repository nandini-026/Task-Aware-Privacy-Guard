
from relevance import analyze_entity_relevance
from ml_relevance import predict_relevance


CONFIDENCE_THRESHOLD = 0.65


def hybrid_entity_relevance(task_description, entity_type):

    rule_result = analyze_entity_relevance(
        task_description,
        entity_type
    )

    ml_result = predict_relevance(
        task_description,
        entity_type
    )

    ml_confidence = ml_result["confidence"]

    # Explicit include instructions take priority.
    if "explicitly requests" in rule_result["reason"].lower():

        final_action = rule_result["action"]
        method = "RULE_BASED"

    # Existing task-specific RETAIN rules take priority.
    elif rule_result["action"] == "RETAIN":

        final_action = "RETAIN"
        method = "RULE_BASED"

    # Uncertain ML predictions default to protection.
    elif ml_confidence < CONFIDENCE_THRESHOLD:

        final_action = "MASK"
        method = "CONSERVATIVE_FALLBACK"

    else:

        final_action = ml_result["action"]
        method = "MACHINE_LEARNING"

    return {
        "action": final_action,
        "method": method,
        "rule_decision": rule_result["action"],
        "ml_decision": ml_result["action"],
        "ml_confidence": ml_confidence,
        "reason": (
            f"Final decision: {final_action}. "
            f"Selected using {method}."
        )
    }


if __name__ == "__main__":

    examples = [
        ("Prepare a contact directory", "PHONE_NUMBER"),
        ("Summarise this message", "EMAIL_ADDRESS"),
        ("Write a personal biography", "PERSON"),
        ("Extract and list the Aadhaar number", "IN_AADHAAR"),
        ("Prepare a financial summary", "CREDIT_CARD")
    ]

    for task, entity in examples:

        result = hybrid_entity_relevance(task, entity)

        print("\nTask:", task)
        print("Entity:", entity)
        print("Rule decision:", result["rule_decision"])
        print("ML decision:", result["ml_decision"])
        print("ML confidence:", round(result["ml_confidence"], 3))
        print("Final decision:", result["action"])
        print("Method:", result["method"])

def analyze_hybrid_relevance(task_description, entities):

    if not isinstance(entities, list):
        raise TypeError("entities must be a list.")

    results = []

    for entity in entities:

        decision = hybrid_entity_relevance(
            task_description,
            entity["type"]
        )

        results.append({
            **entity,
            "action": decision["action"],
            "reason": decision["reason"],
            "decision_method": decision["method"],
            "ml_confidence": decision["ml_confidence"]
        })

    return results
