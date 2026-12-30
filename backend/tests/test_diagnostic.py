from __future__ import annotations

import pytest

from app import diagnostic


def _all_correct_answers() -> dict[str, str]:
    return {
        question["id"]: question.get("answer", "a")
        for question in diagnostic.QUESTIONS
    }


def test_initial_assessment_covers_all_seven_learning_skills():
    assessment = diagnostic.public_assessment()
    assert assessment["id"] == "initial-placement-02-seven-skills"
    skills = {question["skill"] for question in assessment["questions"]}
    assert skills == {
        "vocabulary",
        "grammar",
        "listening",
        "speaking",
        "reading",
        "writing",
        "pronunciation",
    }
    assert assessment["estimated_minutes"] >= 10


def test_listening_questions_include_audio_text_and_public_answers_hide_keys():
    assessment = diagnostic.public_assessment()
    listening = [q for q in assessment["questions"] if q["skill"] == "listening"]
    assert len(listening) >= 2
    assert all(q.get("audio_text") for q in listening)
    assert all("answer" not in q and "accepted_answers" not in q for q in assessment["questions"])


def test_pronunciation_screen_is_explicitly_recognition_not_speech_scoring():
    assessment = diagnostic.public_assessment()
    pronunciation = [q for q in assessment["questions"] if q["skill"] == "pronunciation"]
    assert len(pronunciation) >= 2
    assert all(q.get("kind") == "pronunciation_choice" for q in pronunciation)
    assert "不等同于真实口语发音评分" in assessment["description"]


def test_diagnostic_evaluates_all_items_and_returns_seven_skill_breakdown():
    result = diagnostic.evaluate(_all_correct_answers())
    assert result["correct"] == result["total"] == len(diagnostic.QUESTIONS)
    assert set(result["skill_breakdown"]) == {
        "vocabulary",
        "grammar",
        "listening",
        "speaking",
        "reading",
        "writing",
        "pronunciation",
    }


def test_diagnostic_rejects_missing_and_invalid_answers():
    answers = _all_correct_answers()
    answers.pop(next(iter(answers)))
    with pytest.raises(ValueError):
        diagnostic.evaluate(answers)

    answers = _all_correct_answers()
    first_choice = next(q for q in diagnostic.QUESTIONS if q.get("options"))
    answers[first_choice["id"]] = "not-an-option"
    with pytest.raises(ValueError):
        diagnostic.evaluate(answers)
