from __future__ import annotations

from app import diagnostic


def _answers_with_writing(value: str) -> dict[str, str]:
    return {
        "vocab-01": "a",
        "grammar-01": "b",
        "meaning-01": "a",
        "grammar-02": "b",
        "vocab-02": "b",
        "reading-02": "a",
        "grammar-03": "b",
        "meaning-02": "a",
        "writing-01": value,
    }


def test_unmatched_open_writing_diagnostic_is_unscored_not_marked_wrong():
    result = diagnostic.evaluate(_answers_with_writing("May I have a hot coffee, please?"))
    assert result["correct"] == 8
    assert result["total"] == 8
    assert result["question_count"] == 9
    assert result["unscored_total"] == 1
    assert result["skill_breakdown"]["writing"] == {"correct": 0, "total": 0, "unscored": 1}
    assert "不会直接判错" in result["note_zh"]


def test_curated_correct_writing_answer_is_counted_in_initial_diagnostic():
    result = diagnostic.evaluate(_answers_with_writing("I'd like a hot coffee, please."))
    assert result["correct"] == 9
    assert result["total"] == 9
    assert result["unscored_total"] == 0
    assert result["skill_breakdown"]["writing"] == {"correct": 1, "total": 1, "unscored": 0}
