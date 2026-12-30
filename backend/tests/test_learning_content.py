from __future__ import annotations

from app.learning import SCENARIOS, public_scenario


def test_story_questions_are_english_first_and_hide_answer_keys():
    for scenario in SCENARIOS:
        public = public_scenario(scenario)
        for task in public["tasks"]:
            assert not any("\u4e00" <= char <= "\u9fff" for char in task["prompt"]), task["id"]
            assert "answer" not in task
            assert "feedback_zh" not in task
            assert "accepted_answers" not in task


def test_chinese_support_remains_available_as_an_optional_help_field():
    public = public_scenario(next(item for item in SCENARIOS if item["id"] == "cambridge-cafe-01"))
    task = next(item for item in public["tasks"] if item["id"] == "cafe-01-choice")
    assert task["instruction_zh"]
