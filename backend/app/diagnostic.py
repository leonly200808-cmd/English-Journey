"""Initial placement assessment: transparent, deterministic, and answer-key private."""
from __future__ import annotations

from typing import Any

QUESTIONS: list[dict[str, Any]] = [
    {"id":"vocab-01","skill":"vocabulary","prompt":"What does “usually” mean?","instruction_zh":"选择 usually 的正确意思。","options":[{"id":"a","text":"通常"},{"id":"b","text":"昨天"},{"id":"c","text":"从不"}],"answer":"a"},
    {"id":"grammar-01","skill":"grammar","prompt":"She _____ to work every day.","instruction_zh":"选择正确的动词形式。","options":[{"id":"a","text":"go"},{"id":"b","text":"goes"},{"id":"c","text":"going"}],"answer":"b"},
    {"id":"meaning-01","skill":"reading","prompt":"“I'm looking for the station.” What does the speaker want?","instruction_zh":"读懂这句话：说话的人想做什么？","options":[{"id":"a","text":"寻找车站"},{"id":"b","text":"购买车票"},{"id":"c","text":"询问时间"}],"answer":"a"},
    {"id":"grammar-02","skill":"grammar","prompt":"There _____ two cups on the table.","instruction_zh":"根据 two cups 选择正确形式。","options":[{"id":"a","text":"is"},{"id":"b","text":"are"},{"id":"c","text":"am"}],"answer":"b"},
    {"id":"vocab-02","skill":"vocabulary","prompt":"Which word means “安静的”?","instruction_zh":"选择 quiet 的近义词。","options":[{"id":"a","text":"noisy"},{"id":"b","text":"quiet"},{"id":"c","text":"hungry"}],"answer":"b"},
    {"id":"reading-02","skill":"reading","prompt":"“The café closes at six, so we need to leave before then.” When should they leave?","instruction_zh":"根据句意判断：他们应该什么时候离开？","options":[{"id":"a","text":"六点之前"},{"id":"b","text":"六点之后"},{"id":"c","text":"明天早上"}],"answer":"a"},
    {"id":"grammar-03","skill":"grammar","prompt":"Yesterday, I _____ to the market.","instruction_zh":"注意 Yesterday，选择正确的过去式。","options":[{"id":"a","text":"go"},{"id":"b","text":"went"},{"id":"c","text":"goes"}],"answer":"b"},
    {"id":"meaning-02","skill":"reading","prompt":"A: “Would you mind opening the window?” B: “Not at all.” What does B mean?","instruction_zh":"理解礼貌请求及回答。","options":[{"id":"a","text":"B 不介意，愿意帮忙"},{"id":"b","text":"B 非常介意"},{"id":"c","text":"B 没听懂"}],"answer":"a"}
]

def public_assessment() -> dict[str, Any]:
    return {"id":"initial-placement-01","title":"英语起点诊断","description":"通过词汇、基础语法和阅读理解，初步了解当前水平。结果会结合后续真实练习持续修正。","estimated_minutes":8,"questions":[{key:value for key,value in question.items() if key!="answer"} for question in QUESTIONS]}

def evaluate(answers: dict[str, str]) -> dict[str, Any]:
    if set(answers) != {question["id"] for question in QUESTIONS}:
        raise ValueError("请完成全部诊断题目后再提交")
    if any(answer not in {option["id"] for option in question["options"]} for question in QUESTIONS for answer in [answers[question["id"]]]):
        raise ValueError("存在无效选项，请重新检查")
    correct = sum(answers[question["id"]] == question["answer"] for question in QUESTIONS)
    score = round(correct / len(QUESTIONS) * 100)
    level = "A1" if score < 38 else "A2" if score < 63 else "B1" if score < 88 else "B2"
    by_skill = {}
    for skill in {question["skill"] for question in QUESTIONS}:
        group = [question for question in QUESTIONS if question["skill"] == skill]
        by_skill[skill] = {"correct":sum(answers[item["id"]] == item["answer"] for item in group),"total":len(group)}
    return {"assessment_id":"initial-placement-01","score":score,"correct":correct,"total":len(QUESTIONS),"estimated_level":level,"skill_breakdown":by_skill,"note_zh":"这是初步估测，不是最终定级。系统会根据后续情境练习、表达表现和复习情况动态调整。"}


def build_adaptive_plan(placement: dict[str, Any], evidence: list[dict[str, Any]]) -> dict[str, Any]:
    labels = {"vocabulary":"词汇","grammar":"语法","reading":"阅读","speaking":"口语","listening":"听力","writing":"写作","pronunciation":"发音"}
    priorities = []
    initial = placement.get("skill_breakdown", {})
    for skill, score in initial.items():
        baseline = score["correct"] / max(score["total"], 1)
        observed = [item for item in evidence if item.get("skill") == skill]
        observed_accuracy = sum(bool(item["correct"]) for item in observed) / len(observed) if observed else None
        combined = baseline if observed_accuracy is None else baseline * 0.6 + observed_accuracy * 0.4
        priorities.append({
            "skill": skill,
            "label_zh": labels.get(skill, skill),
            "estimated_accuracy": round(combined * 100),
            "evidence_count": len(observed),
            "basis": "初始诊断" if not observed else "初始诊断 + 实际练习表现",
        })
    priorities.sort(key=lambda item: item["estimated_accuracy"])
    return {
        "daily_goal_minutes": 60,
        "estimated_level": placement["estimated_level"],
        "priority_skills": priorities,
        "daily_blocks": [
            {"minutes": 20, "focus": "真实情境表达", "skills": ["speaking", "listening"]},
            {"minutes": 15, "focus": "薄弱点强化", "skills": [item["skill"] for item in priorities[:2]]},
            {"minutes": 15, "focus": "听辨与跟读", "skills": ["listening", "pronunciation"]},
            {"minutes": 10, "focus": "阅读与简短表达", "skills": ["reading", "writing"]},
        ],
        "adaptive": True,
        "note_zh": "优先级会随着你在真实情境中的答题表现持续调整；当前诊断只作为起点，不会永久固定等级。",
    }
