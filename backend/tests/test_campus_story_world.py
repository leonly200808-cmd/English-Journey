from app import learning


CORE_SCENES = {
    "cambridge-library-01",
    "cambridge-cafe-01",
    "cambridge-classroom-01",
    "cambridge-campus-01",
}


def test_four_home_scenes_have_distinct_environment_assets_and_real_story_goals():
    scenes = [learning.find_scenario(scene_id) for scene_id in CORE_SCENES]
    assert all(scene is not None for scene in scenes)
    assert len({scene["scene_image"] for scene in scenes}) == 4
    for scene in scenes:
        assert scene["scene_image"].startswith("/assets/scenes/")
        assert scene["location_zh"]
        assert scene["episode_title"]
        assert scene["story_goal_zh"]
        assert scene["story_arc_zh"]


def test_extended_story_tasks_remain_paired_with_dialogue_and_have_unique_ids():
    all_ids = set()
    for scene_id in CORE_SCENES:
        scene = learning.find_scenario(scene_id)
        assert len(scene["tasks"]) == len(scene["dialogues"])
        ids = [task["id"] for task in scene["tasks"]]
        assert len(ids) == len(set(ids))
        assert not (all_ids & set(ids))
        all_ids.update(ids)
        assert len(scene["tasks"]) >= 7
        assert any(task["kind"] == "spoken_response" for task in scene["tasks"])
        assert any(task["kind"] == "short_text" for task in scene["tasks"])


def test_scene_cast_can_include_contextual_npcs_without_faking_character_portraits():
    expected_npcs = {
        "cambridge-library-01": "librarian",
        "cambridge-cafe-01": "barista",
        "cambridge-classroom-01": "tutor",
        "cambridge-campus-01": "visitor",
    }
    for scene_id, npc in expected_npcs.items():
        scene = learning.find_scenario(scene_id)
        npc_lines = [
            line
            for dialogue in scene["dialogues"]
            for line in dialogue
            if line["speaker"] == npc
        ]
        assert npc_lines
        assert all(line.get("speaker_name") and line.get("speaker_role_zh") for line in npc_lines)


def test_female_protagonist_route_swaps_the_two_leads_but_keeps_npc_roles():
    scene = learning.find_scenario("cambridge-cafe-01")
    public = learning.public_scenario(scene, protagonist="emma")
    npc_lines = [
        line
        for dialogue in public["dialogues"]
        for line in dialogue
        if line["speaker"] == "barista"
    ]
    assert npc_lines
    assert all(line["speaker_name"] == "Barista" for line in npc_lines)
    assert any(line["speaker"] == "emma" for dialogue in public["dialogues"] for line in dialogue)
    assert any(line["speaker"] == "leon" for dialogue in public["dialogues"] for line in dialogue)


def test_extension_answers_are_evaluated_without_exposing_answer_keys():
    scene = learning.find_scenario("cambridge-library-01")
    public = learning.public_scenario(scene)
    task = next(item for item in public["tasks"] if item["id"] == "library-06-recommend")
    assert "accepted_answers" not in task
    assert "answer" not in task
    result = learning.evaluate(
        "cambridge-library-01",
        "library-06-recommend",
        "Could you recommend a book about Cambridge history?",
    )
    assert result["correct"] is True


def test_added_episodes_are_not_only_background_swaps():
    for scene_id in CORE_SCENES:
        scene = learning.find_scenario(scene_id)
        extension_ids = {task["id"] for task in learning.SCENE_EXTENSIONS[scene_id]["tasks"]}
        extension_tasks = [task for task in scene["tasks"] if task["id"] in extension_ids]
        assert extension_tasks
        assert any(task["kind"] in {"spoken_response", "short_text"} for task in extension_tasks)
        assert any(
            line["speaker"] not in {"emma", "leon"}
            for dialogue in learning.SCENE_EXTENSIONS[scene_id]["dialogues"]
            for line in dialogue
        )


def test_listening_episode_plays_the_information_not_the_question():
    scene = learning.find_scenario("cambridge-campus-01")
    task = next(item for item in scene["tasks"] if item["id"] == "campus-07-event")
    public = learning.public_scenario(scene)
    public_task = next(item for item in public["tasks"] if item["id"] == "campus-07-event")
    assert task["skill"] == "listening"
    assert "this Saturday" in task["audio_text"]
    assert "this Saturday" not in public_task["prompt"]
    assert "audio_text" in public_task


def test_every_word_in_all_four_scene_dialogues_has_offline_translation_and_pronunciation():
    from app import vocabulary

    for scene_id in CORE_SCENES:
        scene = learning.find_scenario(scene_id)
        visible_english = [
            line["text"]
            for dialogue in scene["dialogues"]
            for line in dialogue
        ] + [task["prompt"] for task in scene["tasks"]]
        for text in visible_english:
            for word in __import__("re").findall(r"[^\W\d_]+(?:['’][^\W\d_]+)?", text):
                entry = vocabulary.lookup(word, text)
                assert entry["meaning"] and "还没有可靠的中文词条" not in entry["meaning"], (scene_id, word)
                assert entry["phonetic"], (scene_id, word)


def test_scenario_api_returns_the_exact_requested_scene_id(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from app import storage
    from app.dependencies import current_user
    from app.main import app

    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    monkeypatch.setitem(
        app.dependency_overrides,
        current_user,
        lambda: {"id": 1, "username": "scene-test", "role": "user"},
    )
    with TestClient(app) as client:
        for scene_id, expected_title in (
            ("cambridge-cafe-01", "在剑桥咖啡馆"),
            ("cambridge-library-01", "在学院图书馆"),
        ):
            response = client.get(
                "/api/learning/scenarios/today",
                params={"scenario_id": scene_id},
            )
            assert response.status_code == 200
            body = response.json()
            assert body["id"] == scene_id
            assert body["title"] == expected_title
            assert response.headers["X-EJ-API-Fingerprint"] == "english-journey-api-0.4.8-adaptive-growth-kokoro-v1-recording-proof-v6-reliable-pronunciation-evidence"
            assert response.headers["X-EJ-Scenario-ID"] == scene_id
            assert response.headers["X-EJ-Requested-Scenario-ID"] == scene_id
