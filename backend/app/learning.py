"""Deterministic scenario content and task evaluation.

This module contains product-owned learning content and transparent answer rules.
AI is deliberately not involved in correctness decisions.
"""
from __future__ import annotations

from typing import Any

SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "cambridge-cafe-01",
        "title": "在剑桥咖啡馆",
        "summary": "和同学一起点单、选择座位并进行礼貌交流。",
        "estimated_minutes": 10,
        "skills": ["listening", "speaking", "vocabulary", "grammar"],
        "tasks": [
            {
                "id": "cafe-01-choice",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "Would you like to sit by the window?",
                "instruction_zh": "Emma 问你是否想坐在窗边。选择自然、礼貌的回答。",
                "options": [
                    {"id": "a", "text": "Yes, that would be lovely."},
                    {"id": "b", "text": "I am window."},
                    {"id": "c", "text": "Yesterday I sit."}
                ],
                "answer": "a",
                "feedback_zh": "“Yes, that would be lovely.” 可以自然、礼貌地接受邀请。"
            },
            {
                "id": "cafe-02-order",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "把单词排成自然的句子：我想要一杯热咖啡。",
                "instruction_zh": "选择正确的英文点单表达。",
                "options": [
                    {"id": "a", "text": "I'd like a hot coffee, please."},
                    {"id": "b", "text": "I like hot please coffee."},
                    {"id": "c", "text": "A coffee hot I would."}
                ],
                "answer": "a",
                "feedback_zh": "点单时可以使用 “I'd like …, please.”，礼貌又自然。"
            },
            {
                "id": "cafe-03-fill",
                "kind": "single_choice",
                "skill": "vocabulary",
                "prompt": "Could I have a _____ of water?",
                "instruction_zh": "选择合适的量词，完成点单。",
                "options": [
                    {"id": "a", "text": "glass"},
                    {"id": "b", "text": "window"},
                    {"id": "c", "text": "table"}
                ],
                "answer": "a",
                "feedback_zh": "“a glass of water” 意思是“一杯水”。"
            }
        ]
    }
]


def public_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    """Never send answer keys before submission."""
    return {
        **{key: value for key, value in scenario.items() if key != "tasks"},
        "tasks": [
            {key: value for key, value in task.items() if key not in {"answer", "feedback_zh"}}
            for task in scenario["tasks"]
        ],
    }


def evaluate(scenario_id: str, task_id: str, answer: str) -> dict[str, Any]:
    scenario = next((item for item in SCENARIOS if item["id"] == scenario_id), None)
    if scenario is None:
        raise KeyError("情境不存在")
    task = next((item for item in scenario["tasks"] if item["id"] == task_id), None)
    if task is None:
        raise KeyError("任务不存在")
    option_ids = {option["id"] for option in task["options"]}
    if answer not in option_ids:
        raise ValueError("请选择有效答案")
    return {
        "correct": answer == task["answer"],
        "correct_option_id": task["answer"],
        "feedback_zh": task["feedback_zh"],
    }


def find_scenario(scenario_id: str) -> dict[str, Any] | None:
    return next((item for item in SCENARIOS if item["id"] == scenario_id), None)
