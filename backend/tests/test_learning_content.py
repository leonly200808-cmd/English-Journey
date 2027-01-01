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
            for line in dialogue:
                assert line["text"].strip()
                assert line["translation_zh"].strip()


def test_library_includes_a_real_open_spoken_response_task():
    from app.learning import evaluate, find_scenario

    library = find_scenario("cambridge-library-01")
    task = next(item for item in library["tasks"] if item["id"] == "library-01-find")
    assert task["kind"] == "spoken_response"
    assert task["skill"] == "speaking"
    assert "options" not in task
    result = evaluate("cambridge-library-01", "library-01-find", "Where can I find the history books?")
    assert result["correct"] is True
    assert result["correct_option_id"] == "spoken-response"


def test_spoken_response_rejects_unmatched_transcription_without_exposing_answer():
    from app.learning import evaluate

    result = evaluate("cambridge-library-01", "library-01-find", "I want a cup of coffee")
    assert result["correct"] is None
    assert result["needs_review"] is True
    assert "先不判错" in result["feedback_zh"]


def test_each_core_campus_scenario_has_at_least_one_open_spoken_response():
    from app.learning import SCENARIOS

    core_ids = {
        "cambridge-library-01",
        "cambridge-cafe-01",
        "cambridge-classroom-01",
        "cambridge-campus-01",
    }
    scenarios = [item for item in SCENARIOS if item["id"] in core_ids]
    assert {item["id"] for item in scenarios} == core_ids
    for scenario in scenarios:
        spoken = [task for task in scenario["tasks"] if task["kind"] == "spoken_response"]
        assert spoken, scenario["id"]
        assert all(task["skill"] == "speaking" and task.get("accepted_answers") for task in spoken)


def test_existing_core_scenarios_have_sufficient_depth_and_realistic_duration_estimates():
    from app.learning import find_scenario

    for scenario_id in (
        "cambridge-cafe-01",
        "cambridge-library-01",
        "cambridge-station-01",
        "cambridge-classroom-01",
        "cambridge-campus-01",
    ):
        scenario = find_scenario(scenario_id)
        assert scenario is not None
        assert len(scenario["tasks"]) >= 6
        assert len({task["kind"] for task in scenario["tasks"]}) >= 3
        assert len(scenario["dialogues"]) == len(scenario["tasks"])
        assert scenario["estimated_minutes"] >= len(scenario["tasks"]) * 2


def test_campus_story_includes_claras_research_and_aligned_follow_up_tasks():
    from app.learning import find_scenario

    campus = find_scenario("cambridge-campus-01")
    assert campus is not None
    assert len(campus["dialogues"]) == len(campus["tasks"])
    research_turn = next(
        turn for turn in campus["dialogues"]
        if any(line.get("speaker") == "clara" and "doctorate" in line.get("text", "") for line in turn)
    )
    assert any("green spaces" in line.get("text", "") for line in research_turn)
    assert any(task["id"] == "campus-10-clara-research" and task["skill"] == "speaking" for task in campus["tasks"])
    assert any(task["id"] == "campus-11-clara-slides" and task["skill"] == "writing" for task in campus["tasks"])


def test_vocabulary_lookup_returns_chinese_meaning_for_common_lesson_words():
    from app.vocabulary import lookup

    for word, expected in [
        ("history", "历史"),
        ("librarian", "图书管理员"),
        ("classroom", "教室"),
        ("campus", "校园"),
        ("menu", "菜单"),
        ("direction", "方向"),
    ]:
        result = lookup(word)
        assert expected in result["meaning"]
        assert result["part_of_speech"] != "暂未收录"


def test_vocabulary_lookup_resolves_common_inflected_forms():
    from app.vocabulary import lookup

    assert "找到" in lookup("found")["meaning"]
    assert "正在看" in lookup("looking")["meaning"]
    assert "书" in lookup("books")["meaning"]
    assert "到达" in lookup("arrived")["meaning"]


def test_vocabulary_lookup_preserves_context_for_unknown_words():
    from app.vocabulary import lookup

    result = lookup("unlistedword", "The librarian recommends this title.")
    assert result["part_of_speech"] == "暂未收录"
    assert result["example"] == "The librarian recommends this title."
    assert "不会猜测词义" in result["usage"]


def test_homepage_scenarios_have_distinct_content_and_aligned_dialogues():
    from app.learning import find_scenario

    expected = {
        "cambridge-library-01": ("在学院图书馆", "library-01-find", "history books"),
        "cambridge-cafe-01": ("在剑桥咖啡馆", "cafe-01-choice", "window"),
        "cambridge-classroom-01": ("在学院教室", "classroom-01-ready", "today's lesson"),
        "cambridge-campus-01": ("漫步剑桥校园", "campus-01-directions", "college library"),
    }
    all_task_ids = set()
    for scenario_id, (title, first_task_id, dialogue_phrase) in expected.items():
        scenario = find_scenario(scenario_id)
        assert scenario is not None
        assert scenario["title"] == title
        assert scenario["tasks"][0]["id"] == first_task_id
        assert dialogue_phrase.casefold() in scenario["dialogues"][0][0]["text"].casefold()
        assert len(scenario["tasks"]) == len(scenario["dialogues"])
        task_ids = {task["id"] for task in scenario["tasks"]}
        assert len(task_ids) == len(scenario["tasks"])
        assert not (all_task_ids & task_ids)
        all_task_ids.update(task_ids)

def test_offline_dictionary_fallback_translates_words_outside_the_curated_lesson_list():
    from app.vocabulary import lookup

    for word, expected in [
        ("abandon", "放弃"),
        ("beautiful", "美丽"),
        ("important", "重要"),
        ("opportunity", "机会"),
        ("language", "语言"),
    ]:
        result = lookup(word)
        assert expected in result["meaning"]
        assert result["part_of_speech"] != "暂未收录"


def test_offline_dictionary_lookup_resolves_irregular_forms_and_curly_apostrophes():
    from app.vocabulary import lookup

    assert "去" in lookup("went")["meaning"]
    assert "孩子" in lookup("children")["meaning"]
    assert lookup("you’d")["word"] == "you'd"
    assert "你会" in lookup("you’d")["meaning"]


def test_curated_lesson_glosses_take_precedence_over_general_dictionary_data():
    from app.vocabulary import lookup

    assert lookup("window")["meaning"] == "窗户"


def test_transfer_writing_only_scores_clear_complete_clauses():
    from app import learning

    although = learning.build_transfer_task("cambridge-library-01", "writing-although-contrast")
    assert although is not None
    assert learning.evaluate_transfer(
        although, "Although the weather was bad, we enjoyed the trip."
    )["correct"] is True
    incomplete_although = learning.evaluate_transfer(
        although, "Although the weather was bad."
    )
    assert incomplete_although["correct"] is None
    assert incomplete_although["needs_review"] is True

    whereas = learning.build_transfer_task("cambridge-library-01", "writing-whereas-contrast")
    assert whereas is not None
    assert learning.evaluate_transfer(
        whereas, "The library is quiet, whereas the cafe is busy."
    )["correct"] is True
    incomplete_whereas = learning.evaluate_transfer(
        whereas, "The library is quiet, whereas the cafe."
    )
    assert incomplete_whereas["correct"] is None
    assert incomplete_whereas["needs_review"] is True

    missing_target = learning.evaluate_transfer(
        whereas, "The library is quiet, and the cafe is busy."
    )
    assert missing_target["correct"] is False


def test_every_published_scenario_has_valid_task_id_linked_dialogue_including_extensions_and_transfer():
    from copy import deepcopy
    from app.learning import (
        TRANSFER_PATTERNS,
        build_transfer_dialogue,
        build_transfer_task,
        find_scenario,
        scenario_content_issues,
    )

    scenario_ids = {item["id"] for item in SCENARIOS}
    for scenario_id in scenario_ids:
        scenario = find_scenario(scenario_id)
        assert scenario is not None
        assert scenario_content_issues(scenario) == [], (scenario_id, scenario_content_issues(scenario))

    # Transfer tasks are appended dynamically by the API, so validate every
    # supported pattern with its own contextual two-way dialogue as well.
    base = find_scenario("cambridge-library-01")
    assert base is not None
    for tag in TRANSFER_PATTERNS:
        expanded = deepcopy(base)
        expanded["tasks"].append(build_transfer_task(base["id"], tag))
        expanded["dialogues"].append(build_transfer_dialogue(tag))
        assert scenario_content_issues(expanded) == [], (tag, scenario_content_issues(expanded))
