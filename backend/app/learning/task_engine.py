import re
from typing import Literal

from pydantic import BaseModel, Field, model_validator

TaskType = Literal[
    "single_choice", "multiple_choice", "fill_blank", "reorder", "short_response"
]


class TaskOption(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    text: str = Field(min_length=1, max_length=500)


class TaskDefinition(BaseModel):
    task_id: str = Field(min_length=1, max_length=120)
    task_type: TaskType
    prompt_en: str = Field(min_length=1, max_length=3000)
    instruction_zh: str = Field(min_length=1, max_length=1000)
    options: list[TaskOption] = Field(default_factory=list, max_length=12)
    accepted_answers: list[str] = Field(default_factory=list, max_length=20)
    correct_answer: str | list[str] | None = None
    feedback_zh: str = Field(default="", max_length=1000)
    skill_targets: list[str] = Field(default_factory=list, max_length=7)

    @model_validator(mode="after")
    def validate_task_content(self):
        if self.task_type in {"single_choice", "multiple_choice"} and not self.options:
            raise ValueError("Choice tasks must provide options.")
        if self.task_type in {"fill_blank", "reorder", "short_response"} and not self.accepted_answers:
            raise ValueError("Text-entry tasks must provide accepted answers.")
        if self.task_type in {"single_choice", "multiple_choice"}:
            option_ids = [option.id for option in self.options]
            if len(option_ids) != len(set(option_ids)):
                raise ValueError("Task option IDs must be unique.")
            if not self.accepted_answers or not set(self.accepted_answers).issubset(set(option_ids)):
                raise ValueError("Accepted answers must reference available option IDs.")
        if self.task_type == "single_choice" and len(self.accepted_answers) != 1:
            raise ValueError("Single-choice tasks must have exactly one accepted option ID.")
        return self


class TaskSubmission(BaseModel):
    selected_option_ids: list[str] = Field(default_factory=list, max_length=12)
    text_response: str | None = Field(default=None, max_length=3000)


class TaskEvaluation(BaseModel):
    is_correct: bool
    feedback_zh: str
    correct_answer: str | list[str] | None = None


def _normalize_text(value: str) -> str:
    normalized = value.strip().casefold()
    normalized = re.sub(r"[^\w\s']", "", normalized)
    return " ".join(normalized.split())


def evaluate_task(task: TaskDefinition, submission: TaskSubmission) -> TaskEvaluation:
    """Deterministic evaluation only; no model is allowed to decide correctness."""
    if task.task_type == "single_choice":
        correct = (
            len(submission.selected_option_ids) == 1
            and submission.selected_option_ids[0] in task.accepted_answers
        )
    elif task.task_type == "multiple_choice":
        correct = set(submission.selected_option_ids) == set(task.accepted_answers)
    elif task.task_type == "reorder":
        actual = [part.strip() for part in (submission.text_response or "").split()]
        expected = [part.strip() for part in task.accepted_answers[0].split()]
        correct = [_normalize_text(part) for part in actual] == [
            _normalize_text(part) for part in expected
        ]
    else:
        actual = _normalize_text(submission.text_response or "")
        correct = actual in {_normalize_text(answer) for answer in task.accepted_answers}

    return TaskEvaluation(
        is_correct=correct,
        feedback_zh=task.feedback_zh if correct else "这次回答还不太符合要求，再检查一下题目中的关键信息。",
        correct_answer=task.correct_answer if not correct else None,
    )
