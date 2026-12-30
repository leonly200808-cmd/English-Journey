from __future__ import annotations

from app.learning_plan import build_plan


def test_pronunciation_repeat_completion_never_drives_accuracy_priority():
    evidence = [
        {"skill": "pronunciation", "correct": True, "source": "focused_practice"}
        for _ in range(12)
    ]
    evidence += [
        {"skill": "vocabulary", "correct": False, "source": "focused_practice"}
        for _ in range(3)
    ]

    plan = build_plan(None, evidence)

    assert plan["focus_skill"] == "vocabulary"
    assert all(item["skill"] != "pronunciation" for item in plan["priority_skills"])
    assert all(item["skill"] != "pronunciation" for item in plan["signals"])
    assert plan["observed_attempts"] == 3
    pronunciation = next(item for item in plan["skill_mastery"] if item["skill"] == "pronunciation")
    assert pronunciation["accuracy"] is None
    assert pronunciation["estimated_level"] == "待语音评估"


def test_unknown_or_unscored_events_do_not_become_speaking_evidence():
    evidence = [
        {"skill": "unrecognised-skill", "correct": True},
        {"skill": "speaking", "correct": "unknown"},
        {"skill": "reading", "correct": True},
    ]

    plan = build_plan(None, evidence)

    assert plan["focus_skill"] == "reading"
    assert plan["observed_attempts"] == 1
    assert [item["skill"] for item in plan["priority_skills"]] == ["reading"]


def test_recent_window_uses_latest_thirty_scoreable_events_not_raw_last_thirty():
    evidence = [
        {"skill": "grammar", "correct": False}
        for _ in range(30)
    ]
    evidence += [
        {"skill": "pronunciation", "correct": True}
        for _ in range(40)
    ]

    plan = build_plan(None, evidence)

    assert plan["observed_attempts"] == 30
    assert plan["focus_skill"] == "grammar"
    assert plan["focus_accuracy"] == 0


def test_diagnostic_pronunciation_recognition_is_not_reported_as_pronunciation_accuracy():
    diagnostic = {
        "estimated_level": "A2",
        "skill_breakdown": {
            "pronunciation": {"correct": 4, "total": 4},
            "grammar": {"correct": 1, "total": 3},
        },
    }

    plan = build_plan(diagnostic, [])

    assert all(item["skill"] != "pronunciation" for item in plan["priority_skills"])
    assert all(item["skill"] != "pronunciation" for item in plan["signals"])
    pronunciation = next(item for item in plan["skill_mastery"] if item["skill"] == "pronunciation")
    assert pronunciation["accuracy"] is None
    assert pronunciation["estimated_level"] == "A2"
