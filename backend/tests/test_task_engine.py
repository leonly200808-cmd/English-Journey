import pytest
from pydantic import ValidationError

from app.learning.task_engine import TaskDefinition, TaskSubmission, evaluate_task


def test_single_choice_evaluation_keeps_feedback_separate_from_selection():
    task = TaskDefinition(
        task_id="cafe-seat-01",
        task_type="single_choice",
        prompt_en="Is this seat free?",
        instruction_zh="选择自然的回答。",
        options=[
            {"id": "yes", "text": "Yes, it is. Please sit down."},
            {"id": "coffee", "text": "I like coffee."},
        ],
        accepted_answers=["yes"],
        correct_answer="Yes, it is. Please sit down.",
        feedback_zh="很好，这个回答自然且礼貌。",
        skill_targets=["listening", "speaking"],
    )
    correct = evaluate_task(task, TaskSubmission(selected_option_ids=["yes"]))
    incorrect = evaluate_task(task, TaskSubmission(selected_option_ids=["coffee"]))

    assert correct.is_correct is True
    assert correct.correct_answer is None
    assert incorrect.is_correct is False
    assert incorrect.correct_answer == "Yes, it is. Please sit down."


def test_multiple_choice_requires_exact_set_without_order_dependence():
    task = TaskDefinition(
        task_id="multi-01",
        task_type="multiple_choice",
        prompt_en="Choose the polite phrases.",
        instruction_zh="选择所有礼貌表达。",
        options=[
            {"id": "a", "text": "Could you help me?"},
            {"id": "b", "text": "Move."},
            {"id": "c", "text": "Thank you."},
        ],
        accepted_answers=["a", "c"],
    )
    assert evaluate_task(task, TaskSubmission(selected_option_ids=["c", "a"])).is_correct
    assert not evaluate_task(task, TaskSubmission(selected_option_ids=["a"])).is_correct


def test_fill_blank_accepts_case_and_whitespace_variants():
    task = TaskDefinition(
        task_id="blank-01",
        task_type="fill_blank",
        prompt_en="I ___ to school every day.",
        instruction_zh="填写正确的动词。",
        accepted_answers=["go"],
    )
    assert evaluate_task(task, TaskSubmission(text_response=" GO ")).is_correct


def test_reorder_checks_word_order():
    task = TaskDefinition(
        task_id="order-01",
        task_type="reorder",
        prompt_en="Put the words in order.",
        instruction_zh="组成正确句子。",
        accepted_answers=["I would like some water"],
    )
    assert evaluate_task(task, TaskSubmission(text_response="I would like some water")).is_correct
    assert not evaluate_task(task, TaskSubmission(text_response="I like would some water")).is_correct


def test_invalid_choice_task_cannot_be_published():
    with pytest.raises(ValidationError):
        TaskDefinition(
            task_id="bad-choice",
            task_type="single_choice",
            prompt_en="Choose.",
            instruction_zh="选择。",
            options=[],
            accepted_answers=["a"],
        )
