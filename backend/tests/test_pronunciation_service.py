from app import pronunciation_service, skill_practice


def test_pronunciation_feedback_explains_high_confidence_phone_errors():
    feedback = pronunciation_service.build_feedback({
        "reliable": True,
        "score": 78.4,
        "differences": {
            "errors": [{
                "word": "three",
                "expected": "θriː",
                "actual": "triː",
                "confidence": 0.88,
                "phones": [{"expected": "θ", "heard": "t", "confidence": 0.91}],
            }]
        },
    })

    assert feedback["available"] is True
    assert feedback["reliable"] is True
    assert feedback["issues"][0]["word"] == "three"
    assert feedback["issues"][0]["expected_phone"] == "θ"
    assert "上下牙齿之间" in feedback["issues"][0]["tip_zh"]


def test_pronunciation_feedback_suppresses_unreliable_scores_and_errors():
    feedback = pronunciation_service.build_feedback({
        "reliable": False,
        "score": 12,
        "reasons": ["audio too noisy"],
        "differences": {"errors": [{"word": "hello", "confidence": 0.99}]},
    })

    assert feedback["reliable"] is False
    assert feedback["score"] is None
    assert feedback["issues"] == []


def test_repeat_practice_exposes_reference_sentence_for_phoneme_assessment():
    texts = skill_practice.expected_speech_texts("pronunciation", "pron-a1-01")
    assert texts
    assert texts[0] == "Hello, Emma."


def test_spoken_response_accepts_punctuation_and_natural_greeting_variant():
    assert skill_practice.evaluate("speaking", "speak-a1-01", "Hi Emma!")["correct"] is True
