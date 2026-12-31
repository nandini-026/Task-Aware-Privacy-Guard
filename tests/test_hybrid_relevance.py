import hybrid_relevance


def test_explicit_request_uses_rule_based():
    result = hybrid_relevance.hybrid_entity_relevance(
        "Extract and list the Aadhaar number",
        "IN_AADHAAR"
    )

    assert result["action"] == "RETAIN"
    assert result["method"] == "RULE_BASED"


def test_rule_based_contact_task_retain(monkeypatch):
    monkeypatch.setattr(
        hybrid_relevance,
        "predict_relevance",
        lambda task, entity: {
            "action": "MASK",
            "confidence": 0.50,
            "method": "ML"
        }
    )

    result = hybrid_relevance.hybrid_entity_relevance(
        "Prepare a contact directory",
        "PHONE_NUMBER"
    )

    assert result["action"] == "RETAIN"
    assert result["method"] == "RULE_BASED"


def test_low_confidence_defaults_to_mask(monkeypatch):
    monkeypatch.setattr(
        hybrid_relevance,
        "predict_relevance",
        lambda task, entity: {
            "action": "RETAIN",
            "confidence": 0.60,
            "method": "ML"
        }
    )

    result = hybrid_relevance.hybrid_entity_relevance(
        "Some unrelated task",
        "PHONE_NUMBER"
    )

    assert result["action"] == "MASK"
    assert result["method"] == "CONSERVATIVE_FALLBACK"


def test_high_confidence_uses_ml(monkeypatch):
    monkeypatch.setattr(
        hybrid_relevance,
        "predict_relevance",
        lambda task, entity: {
            "action": "MASK",
            "confidence": 0.90,
            "method": "ML"
        }
    )

    result = hybrid_relevance.hybrid_entity_relevance(
        "Some unrelated task",
        "PHONE_NUMBER"
    )

    assert result["action"] == "MASK"
    assert result["method"] == "MACHINE_LEARNING"


def test_analyze_hybrid_preserves_entity_fields(monkeypatch):
    monkeypatch.setattr(
        hybrid_relevance,
        "predict_relevance",
        lambda task, entity: {
            "action": "MASK",
            "confidence": 0.90,
            "method": "ML"
        }
    )

    entities = [
        {
            "entity": "1234567890",
            "type": "PHONE_NUMBER",
            "start": 0,
            "end": 10
        }
    ]

    results = hybrid_relevance.analyze_hybrid_relevance(
        "Some unrelated task",
        entities
    )

    assert results[0]["entity"] == "1234567890"
    assert results[0]["start"] == 0
    assert results[0]["action"] == "MASK"
    assert results[0]["decision_method"] == "MACHINE_LEARNING"