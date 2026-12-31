
"""
Task-Aware Privacy Guard
Module: Task Relevance Analysis

Purpose:
Determine whether detected sensitive entities are necessary
for the user's requested task.

Initial implementation: Explainable rule-based decision engine.
"""

import re
from typing import Any


SUPPORTED_ENTITY_TYPES = {
    "PERSON",
    "PHONE_NUMBER",
    "EMAIL_ADDRESS",
    "LOCATION",
    "ADDRESS",
    "DATE_TIME",
    "IN_AADHAAR",
    "IN_PAN",
    "CREDIT_CARD",
    "IP_ADDRESS",
    "URL",
    "RESIDENTIAL_ADDRESS"
}


CONTACT_TASK_KEYWORDS = (
    "extract contact",
    "contact details",
    "contact information",
    "contact list",
    "contact directory",
    "prepare a contact directory",
    "create a contact directory",
    "customer contact",
    "phone directory",
    "create a phone directory",
    "list phone numbers",
    "list email addresses",
)

PERSON_TASK_KEYWORDS = (
    "personal introduction",
    "write my introduction",
    "write an introduction for",
    "personalized letter",
    "personalised letter",
    "draft a biography",
    "write a biography",
)


LOCATION_TASK_KEYWORDS = (
    "extract address",
    "contact address",
    "delivery address",
    "shipping address",
    "directions to",
    "list locations",
)


# Explicit requests to include particular information.
EXPLICIT_INCLUDE_PATTERNS = {

    "PHONE_NUMBER": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(phone number|mobile number|phone|mobile)\b",
    ),

    "EMAIL_ADDRESS": (
    r"\b(include|retain|keep|show|provide|extract|list)\b"
    r".{0,35}\b(email address|email|e-mail)\b",

    r"\b(with|and|along with)\b"
    r".{0,35}\b(email addresses|email address|emails|email)\b",
),

    "PERSON": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(name|names)\b",
    ),

    "LOCATION": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(location|locations|city|place)\b",
    ),

    "ADDRESS": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(address|addresses)\b",
    ),

    "RESIDENTIAL_ADDRESS": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(residential address|home address|house address|address)\b",
    ),

    "IN_PAN": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(pan number|pan)\b",
    ),

    "IN_AADHAAR": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(aadhaar number|aadhaar)\b",
    ),

    "CREDIT_CARD": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(credit card number|credit card)\b",
    ),

    "IP_ADDRESS": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(ip address)\b",
    ),

    "DATE_TIME": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(date|time|datetime)\b",
    ),

    "URL": (
        r"\b(include|retain|keep|show|provide|extract|list)\b"
        r".{0,35}\b(url|website|link)\b",
    ),
}


def normalize_entity_type(entity_type: str) -> str:
    """Normalize entity labels returned by the detector."""
    return str(entity_type).strip().upper()


def has_explicit_include_request(task: str, entity_type: str) -> bool:
    """Check whether the task explicitly asks to include an entity type."""

    patterns = EXPLICIT_INCLUDE_PATTERNS.get(entity_type, ())

    return any(
        re.search(pattern, task, flags=re.IGNORECASE)
        for pattern in patterns
    )


def analyze_entity_relevance(
    task_description: str,
    entity_type: str,
) -> dict[str, Any]:

    task = str(task_description).strip().lower()
    entity_type = normalize_entity_type(entity_type)

    if not task:
        return {
            "action": "MASK",
            "reason": "No task description provided; protecting by default."
        }

    if entity_type not in SUPPORTED_ENTITY_TYPES:
        return {
            "action": "MASK",
            "reason": "Entity type is unsupported; protecting by default."
        }

    # Explicit user request takes priority.
    if has_explicit_include_request(task, entity_type):
        return {
            "action": "RETAIN",
            "reason": (
                f"The task explicitly requests {entity_type} information."
            )
        }

    # Contact extraction tasks.
    # Contact extraction tasks.
    # Contact extraction tasks.
    if any(keyword in task for keyword in CONTACT_TASK_KEYWORDS):

        if entity_type == "PHONE_NUMBER":
           return {
            "action": "RETAIN",
            "reason": "Phone numbers are required for this contact extraction task."
           }

        if entity_type == "EMAIL_ADDRESS":
            if "contact details" in task or "contact information" in task:
              return {
                "action": "RETAIN",
                "reason": "Complete contact details were requested."
              }

            return {
                "action": "MASK",
                "reason": "Email addresses were not requested for this contact directory task."
            }

        if entity_type == "PERSON":
            if "contact directory" in task or "phone directory" in task:
               return {
                "action": "RETAIN",
                "reason": "Names are required for this directory task."
               }

    # Personal writing tasks.
    if any(keyword in task for keyword in PERSON_TASK_KEYWORDS):
        if entity_type == "PERSON":
            return {
                "action": "RETAIN",
                "reason": (
                    "A person's name may be needed for this personal writing task."
                )
            }

    # Address and location extraction tasks.
    if any(keyword in task for keyword in LOCATION_TASK_KEYWORDS):
        if entity_type in {
            "ADDRESS",
            "LOCATION",
            "RESIDENTIAL_ADDRESS"
        }:
            return {
                "action": "RETAIN",
                "reason": "Location information is required for this task."
            }

    # Default: protect information not established as necessary.
    return {
        "action": "MASK",
        "reason": (
            f"{entity_type} information is not established as necessary "
            "for the requested task."
        )
    }


def analyze_relevance(
    task_description: str,
    entities: list[dict[str, Any]],
) -> list[dict[str, Any]]:

    if not isinstance(entities, list):
        raise TypeError("entities must be a list.")

    results = []

    for item in entities:

        if not isinstance(item, dict):
            raise ValueError("Each entity must be a dictionary.")

        required_fields = {"entity", "type", "start", "end"}
        missing_fields = required_fields - item.keys()

        if missing_fields:
            raise ValueError(
                f"Entity is missing required fields: {sorted(missing_fields)}"
            )

        start = item["start"]
        end = item["end"]

        if (
            isinstance(start, bool)
            or isinstance(end, bool)
            or not isinstance(start, int)
            or not isinstance(end, int)
            or start < 0
            or end <= start
        ):
            raise ValueError("Invalid entity character positions.")

        decision = analyze_entity_relevance(
            task_description=task_description,
            entity_type=item["type"],
        )

        results.append({
            **item,
            "action": decision["action"],
            "reason": decision["reason"],
        })

    return results
