from app import pronunciation_service, skill_practice, speech_service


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


def test_unreliable_pronunciation_result_never_exposes_a_score_or_guesses():
    result = pronunciation_service.build_feedback({
        "reliable": False,
        "score": 92,
        "reasons": ["not said: hello"],
        "differences": {
            "errors": [{
                "word": "hello",
                "confidence": 0.99,
                "phones": [{"expected": "h", "heard": "f", "confidence": 0.99}],
            }]
        },
    })
    assert result["available"] is True
    assert result["reliable"] is False
    assert result["score"] is None
    assert result["issues"] == []
    assert result["reasons"] == ["not said: hello"]


def test_only_the_two_highest_confidence_word_issues_are_reported():
    result = pronunciation_service.build_feedback({
        "reliable": True,
        "score": 78.6,
        "differences": {
            "errors": [
                {"word": "think", "expected": "θɪŋk", "actual": "sɪŋk", "confidence": 0.91,
                 "phones": [{"expected": "θ", "heard": "s", "confidence": 0.94}]},
                {"word": "very", "expected": "vɛɹi", "actual": "wɛɹi", "confidence": 0.82,
                 "phones": [{"expected": "v", "heard": "w", "confidence": 0.88}]},
                {"word": "little", "expected": "lɪtəl", "actual": "lɪtəl", "confidence": 0.70,
                 "phones": [{"expected": "l", "heard": "l", "confidence": 0.99}]},
            ]
        },
    })
    assert result["score"] == 79
    assert [issue["word"] for issue in result["issues"]] == ["think", "very"]
    assert [issue["confidence"] for issue in result["issues"]] == [0.91, 0.82]
    assert result["issues"][0]["expected_phone"] == "θ"
    assert result["issues"][0]["heard_phone"] == "s"


def test_low_confidence_word_difference_is_not_presented_as_certain_error():
    result = pronunciation_service.build_feedback({
        "reliable": True,
        "score": 81,
        "differences": {
            "errors": [{
                "word": "water", "expected": "wɔtɚ", "actual": "wɑtɚ", "confidence": 0.42,
                "phones": [{"expected": "ɔ", "heard": "ɑ", "confidence": 0.48}],
            }]
        },
    })
    assert result["issues"] == []
    assert "没有发现达到提示阈值" in result["feedback_zh"]


def test_open_ended_speaking_scores_the_words_the_learner_actually_said():
    reference = speech_service._select_pronunciation_reference(
        "I would love a cup of tea.",
        ["Can I have a cup of tea, please?", "I'd like some tea."],
        use_transcript_as_reference=True,
    )
    assert reference == "I would love a cup of tea."


def test_speaking_uses_curated_reference_when_a_natural_variant_matches():
    reference = speech_service._select_pronunciation_reference(
        "Hi Emma!",
        ["Hello, Emma.", "hi emma"],
        use_transcript_as_reference=True,
    )
    assert reference == "hi emma"


def test_pronunciation_repeat_keeps_its_fixed_reference_sentence():
    reference = speech_service._select_pronunciation_reference(
        "I said something different.",
        ["Hello, Emma."],
        use_transcript_as_reference=False,
    )
    assert reference == "Hello, Emma."
