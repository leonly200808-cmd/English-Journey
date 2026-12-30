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
        "estimated_minutes": 18,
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
                "prompt": "Choose a natural way to order a hot coffee.",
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
            },
            {
                "id": "cafe-04-extra",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "Emma asks: “Would you like anything else?”",
                "instruction_zh": "你已经点好咖啡，不需要其他东西。选择自然的回答。",
                "options": [
                    {"id": "a", "text": "No, that's all, thank you."},
                    {"id": "b", "text": "No, I am all."},
                    {"id": "c", "text": "Yesterday, please."}
                ],
                "answer": "a",
                "feedback_zh": "“No, that's all, thank you.” 意思是“不用了，就这些，谢谢”。"
            },
            {
                "id": "cafe-05-grammar",
                "kind": "single_choice",
                "skill": "grammar",
                "prompt": "There _____ two people waiting outside.",
                "instruction_zh": "two people 是复数，选择正确的 be 动词。",
                "options": [
                    {"id": "a", "text": "is"},
                    {"id": "b", "text": "are"},
                    {"id": "c", "text": "am"}
                ],
                "answer": "b",
                "feedback_zh": "There are 用于引出复数的人或物；There is 用于单数。"
            },
            {
                "id": "cafe-06-payment",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "You want to pay by card. What can you say?",
                "instruction_zh": "你想用银行卡付款，选择礼貌、自然的问法。",
                "options": [
                    {"id": "a", "text": "Can I pay by card, please?"},
                    {"id": "b", "text": "I card money."},
                    {"id": "c", "text": "Where is my coffee yesterday?"}
                ],
                "answer": "a",
                "feedback_zh": "“Can I pay by card, please?” 是询问能否刷卡的自然表达。"
            }
        ]
    },
    {
        "id": "cambridge-library-01",
        "title": "在学院图书馆",
        "summary": "和同学寻找书籍、询问借阅规则，并安静地讨论学习安排。",
        "estimated_minutes": 16,
        "skills": ["reading", "speaking", "vocabulary", "grammar"],
        "tasks": [
            {"id":"library-01-find","kind":"single_choice","skill":"speaking","prompt":"You cannot find the history section. What should you ask?","instruction_zh":"你找不到历史书区，怎样礼貌地向图书管理员询问？","options":[{"id":"a","text":"Could you tell me where the history section is?"},{"id":"b","text":"I history where."},{"id":"c","text":"Give history now."}],"answer":"a","feedback_zh":"“Could you tell me where … is?” 是礼貌询问地点的自然表达。"},
            {"id":"library-02-rule","kind":"single_choice","skill":"reading","prompt":"Books can be borrowed for two weeks. What does this mean?","instruction_zh":"理解图书馆规则：书可以借多久？","options":[{"id":"a","text":"Two days"},{"id":"b","text":"Two weeks"},{"id":"c","text":"Two months"}],"answer":"b","feedback_zh":"“for two weeks” 表示借阅期限为两周。"},
            {"id":"library-03-quiet","kind":"single_choice","skill":"vocabulary","prompt":"Please keep your voice _____ in the library.","instruction_zh":"图书馆需要保持安静，选择合适的词。","options":[{"id":"a","text":"quiet"},{"id":"b","text":"hungry"},{"id":"c","text":"expensive"}],"answer":"a","feedback_zh":"quiet 是“安静的”，常用于提醒大家保持安静。"},
            {"id":"library-04-plan","kind":"single_choice","skill":"grammar","prompt":"Emma usually _____ in the library after class.","instruction_zh":"usually 表示通常发生的习惯，选择正确形式。","options":[{"id":"a","text":"study"},{"id":"b","text":"studies"},{"id":"c","text":"studying"}],"answer":"b","feedback_zh":"主语 Emma 是第三人称单数，一般现在时动词通常加 -s。"},
            {"id":"library-05-writing","kind":"short_text","skill":"writing","prompt":"Write a polite sentence to tell the librarian what you would like to do.","instruction_zh":"你想告诉图书管理员：我想借这本书。试着用英文写出来。可以使用 I'd like to... 这个礼貌句型。","accepted_answers":["I'd like to borrow this book, please.","I would like to borrow this book, please."],"answer":"I'd like to borrow this book, please.","feedback_zh":"“I'd like to borrow this book, please.” 意思是“我想借这本书”，是礼貌、自然的表达。"},
        ]
    },
    {
        "id": "cambridge-station-01",
        "title": "在火车站出行",
        "summary": "和 Emma 一起确认站台、发车时间，并处理简单的出行问题。",
        "estimated_minutes": 18,
        "skills": ["listening", "speaking", "reading", "vocabulary", "grammar"],
        "tasks": [
            {"id":"station-01-platform","kind":"single_choice","skill":"speaking","prompt":"You need the platform number. What should you ask?","instruction_zh":"你想知道火车在哪个站台出发，选择自然的问法。","options":[{"id":"a","text":"Which platform does the train leave from?"},{"id":"b","text":"Where train yesterday?"},{"id":"c","text":"I platform number."}],"answer":"a","feedback_zh":"“Which platform …?” 可以用来询问站台。"},
            {"id":"station-02-time","kind":"single_choice","skill":"listening","prompt":"The announcement says: “The train leaves at quarter past nine.” What time is it?","instruction_zh":"先点击“听一听”听清句子，再选择发车时间。","audio_text":"The train leaves at quarter past nine.","options":[{"id":"a","text":"9:15"},{"id":"b","text":"9:45"},{"id":"c","text":"9:05"}],"answer":"a","feedback_zh":"quarter past nine 是九点一刻，也就是 9:15。"},
            {"id":"station-03-ticket","kind":"single_choice","skill":"vocabulary","prompt":"A return ticket lets you travel there and _____.","instruction_zh":"return ticket 是往返票，选择与 there 相对应的词。","options":[{"id":"a","text":"back"},{"id":"b","text":"quiet"},{"id":"c","text":"early"}],"answer":"a","feedback_zh":"there and back 表示往返。"},
            {"id":"station-04-delay","kind":"single_choice","skill":"reading","prompt":"“The train is delayed by 20 minutes.” What should passengers expect?","instruction_zh":"理解车站通知：列车会怎样？","options":[{"id":"a","text":"It will arrive or leave 20 minutes later."},{"id":"b","text":"It is cancelled."},{"id":"c","text":"It is 20 minutes early."}],"answer":"a","feedback_zh":"delayed by 20 minutes 表示延误 20 分钟。"}
        ]
    }
]


def public_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    """Never send answer keys before submission."""
    return {
        **{key: value for key, value in scenario.items() if key != "tasks"},
        "tasks": [
            {key: value for key, value in task.items() if key not in {"answer", "feedback_zh", "accepted_answers"}}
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
    if task["kind"] == "short_text":
        normalized = " ".join(answer.casefold().strip().split())
        accepted = {" ".join(value.casefold().strip().split()) for value in task.get("accepted_answers", [task["answer"]])}
        if not normalized or len(normalized) > 300:
            raise ValueError("请输入不超过300个字符的英文表达")
        correct = normalized in accepted
        return {
            "correct": correct,
            "correct_option_id": "written-response" if correct else "",
            "feedback_zh": task["feedback_zh"] if correct else "先检查句型和关键词，再试一次。参考句型：I'd like to…",
        }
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
