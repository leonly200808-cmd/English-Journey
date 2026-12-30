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


def test_every_scenario_task_has_a_character_dialogue_pair():
    for scenario in SCENARIOS:
        dialogues = scenario.get("dialogues", [])
        assert len(dialogues) == len(scenario["tasks"]), scenario["id"]
        for dialogue in dialogues:
            assert len(dialogue) >= 2
            assert {line["speaker"] for line in dialogue} >= {"emma", "leon"}
            assert {line["speaker"] for line in dialogue} <= {"emma", "leon", "venus", "clara"}
            for line in dialogue:
                assert line["text"].strip()
                assert line["translation_zh"].strip()


def test_campus_scenario_library_supports_a_full_daily_learning_target():
    ids = {scenario["id"] for scenario in SCENARIOS}
    assert "cambridge-society-fair-01" in ids
    assert "cambridge-careers-office-01" in ids
    assert sum(scenario["estimated_minutes"] for scenario in SCENARIOS) >= 60

    for scenario in SCENARIOS:
        assert len(scenario["tasks"]) == len(scenario["dialogues"])
        assert len(scenario["tasks"]) >= 6
        assert len({task["id"] for task in scenario["tasks"]}) == len(scenario["tasks"])


def test_new_scenarios_keep_answer_keys_private_and_chinese_support_available():
    for scenario_id in ("cambridge-society-fair-01", "cambridge-careers-office-01"):
        scenario = next(item for item in SCENARIOS if item["id"] == scenario_id)
        public = public_scenario(scenario)
        assert all("answer" not in task for task in public["tasks"])
        assert all("feedback_zh" not in task for task in public["tasks"])
        assert all(task.get("instruction_zh") for task in public["tasks"])
        assert any(task.get("audio_text") for task in public["tasks"])
        assert any(task["kind"] == "short_text" for task in public["tasks"])


def test_venus_and_clara_are_used_only_in_their_relevant_campus_scenarios():
    from pathlib import Path

    society = next(item for item in SCENARIOS if item["id"] == "cambridge-society-fair-01")
    careers = next(item for item in SCENARIOS if item["id"] == "cambridge-careers-office-01")
    assert any(line["speaker"] == "venus" for dialogue in society["dialogues"] for line in dialogue)
    assert not any(line["speaker"] == "clara" for dialogue in society["dialogues"])
    assert any(line["speaker"] == "clara" for dialogue in careers["dialogues"])
    assert not any(line["speaker"] == "venus" for dialogue in careers["dialogues"])

    asset_dir = Path(__file__).resolve().parents[2] / "frontend/public/assets"
    assert (asset_dir / "venus-avatar.jpg").is_file()
    assert (asset_dir / "clara-avatar.jpg").is_file()


def test_female_story_route_swaps_peer_and_learner_roles_without_mutating_source_content():
    from app import learning

    original = learning.find_scenario("cambridge-cafe-01")
    female = learning.public_scenario(original, protagonist="emma")
    assert female["dialogues"][0][0]["speaker"] == "leon"
    assert female["dialogues"][0][1]["speaker"] == "emma"
    assert "Leon asks" in learning.swap_character_names("Emma asks")
    assert "Emma asks" in learning.swap_character_names("Leon asks")
    assert original["dialogues"][0][0]["speaker"] == "emma"
    assert "Emma asks" in original["tasks"][3]["prompt"]
    assert "Leon asks" in female["tasks"][3]["prompt"]
