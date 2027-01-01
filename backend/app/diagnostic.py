"""Initial placement assessment: transparent, deterministic, and answer-key private."""
from __future__ import annotations

from typing import Any

SKILL_NAMES = ("vocabulary", "grammar", "listening", "speaking", "reading", "writing", "pronunciation")

QUESTIONS: list[dict[str, Any]] = [
    {"id":"vocab-01","skill":"vocabulary","prompt":"What does “usually” mean?","instruction_zh":"选择 usually 的正确意思。","options":[{"id":"a","text":"通常"},{"id":"b","text":"昨天"},{"id":"c","text":"从不"}],"answer":"a"},
    {"id":"grammar-01","skill":"grammar","prompt":"She _____ to work every day.","instruction_zh":"选择正确的动词形式。","options":[{"id":"a","text":"go"},{"id":"b","text":"goes"},{"id":"c","text":"going"}],"answer":"b"},
    {"id":"meaning-01","skill":"reading","prompt":"“I'm looking for the station.” What does the speaker want?","instruction_zh":"读懂这句话：说话的人想做什么？","options":[{"id":"a","text":"寻找车站"},{"id":"b","text":"购买车票"},{"id":"c","text":"询问时间"}],"answer":"a"},
    {"id":"grammar-02","skill":"grammar","prompt":"There _____ two cups on the table.","instruction_zh":"根据 two cups 选择正确形式。","options":[{"id":"a","text":"is"},{"id":"b","text":"are"},{"id":"c","text":"am"}],"answer":"b"},
    {"id":"vocab-02","skill":"vocabulary","prompt":"Which word means “安静的”?","instruction_zh":"选择 quiet 的近义词。","options":[{"id":"a","text":"noisy"},{"id":"b","text":"quiet"},{"id":"c","text":"hungry"}],"answer":"b"},
    {"id":"reading-02","skill":"reading","prompt":"“The café closes at six, so we need to leave before then.” When should they leave?","instruction_zh":"根据句意判断：他们应该什么时候离开？","options":[{"id":"a","text":"六点之前"},{"id":"b","text":"六点之后"},{"id":"c","text":"明天早上"}],"answer":"a"},
    {"id":"grammar-03","skill":"grammar","prompt":"Yesterday, I _____ to the market.","instruction_zh":"注意 Yesterday，选择正确的过去式。","options":[{"id":"a","text":"go"},{"id":"b","text":"went"},{"id":"c","text":"goes"}],"answer":"b"},
    {"id":"meaning-02","skill":"reading","prompt":"A: “Would you mind opening the window?” B: “Not at all.” What does B mean?","instruction_zh":"理解礼貌请求及回答。","options":[{"id":"a","text":"B 不介意，愿意帮忙"},{"id":"b","text":"B 非常介意"},{"id":"c","text":"B 没听懂"}],"answer":"a"},
    {"id":"writing-01","skill":"writing","kind":"short_text","prompt":"Write this in English: 我想要一杯热咖啡。","instruction_zh":"请用英文写出这句话。可以使用 I'd like... 这个礼貌句型。","accepted_answers":["I'd like a hot coffee, please.","I would like a hot coffee, please.","I'd like a hot coffee.","I would like a hot coffee.","I want a hot coffee, please.","I want a hot coffee.","Can I have a hot coffee, please?","Could I have a hot coffee, please?","A hot coffee, please."],"answer":"I'd like a hot coffee, please."}
]

def public_assessment() -> dict[str, Any]:
    return {"id":"initial-placement-01","title":"英语起点诊断","description":"本轮先测词汇、语法、阅读与基础写作；听力、口语和发音会在对应练习中独立收集证据，不会用其他能力代替评分。","estimated_minutes":10,"questions":[{key:value for key,value in question.items() if key not in {"answer", "accepted_answers"}} for question in QUESTIONS]}

def evaluate(answers: dict[str, str]) -> dict[str, Any]:
    if set(answers) != {question["id"] for question in QUESTIONS}:
        raise ValueError("请完成全部诊断题目后再提交")
    def is_correct(question: dict[str, Any]) -> bool | None:
        answer = answers[question["id"]]
        if question.get("kind") == "short_text":
            normalized = " ".join(answer.casefold().strip().split())
            accepted = {" ".join(value.casefold().strip().split()) for value in question.get("accepted_answers", [question["answer"]])}
            if not normalized or len(normalized) > 300:
                raise ValueError("请填写英文句子（不超过300个字符）")
            # A single open writing prompt cannot safely reject every valid
            # sentence outside the curated examples. Unknown wording is unscored.
            return True if normalized in accepted else None
        if answer not in {option["id"] for option in question["options"]}:
            raise ValueError("存在无效选项，请重新检查")
        return answer == question["answer"]

    correctness = {question["id"]: is_correct(question) for question in QUESTIONS}
    correct = sum(value is True for value in correctness.values())
    scored_questions = [question for question in QUESTIONS if correctness[question["id"]] is not None]
    scored_total = len(scored_questions)
    unscored_total = len(QUESTIONS) - scored_total
    score = round(correct / scored_total * 100) if scored_total else 0
    level = "A1" if score < 38 else "A2" if score < 63 else "B1" if score < 88 else "B2"
    by_skill = {}
    for skill in {question["skill"] for question in QUESTIONS}:
        group = [question for question in QUESTIONS if question["skill"] == skill]
        scored = [item for item in group if correctness[item["id"]] is not None]
        skill_result = {
            "correct": sum(correctness[item["id"]] is True for item in scored),
            "total": len(scored),
        }
        if len(group) > len(scored):
            skill_result["unscored"] = len(group) - len(scored)
        by_skill[skill] = skill_result
    for skill in SKILL_NAMES:
        by_skill.setdefault(skill, {"correct": 0, "total": 0})
    assessed_skills = [skill for skill in SKILL_NAMES if by_skill[skill]["total"] > 0]
    pending_skills = [skill for skill in SKILL_NAMES if by_skill[skill]["total"] == 0]
    note = "这是初步估测，不是最终定级。听力、口语和发音尚未在本轮独立测评，系统会在对应练习中收集可靠证据，再逐步校准这三项能力。"
    if unscored_total:
        note += " 开放式写作答案未命中示范句时不会直接判错，本次暂不计分，后续通过更多写作证据评估。"
    return {
        "assessment_id": "initial-placement-01", "score": score, "correct": correct,
        "total": scored_total, "question_count": len(QUESTIONS), "unscored_total": unscored_total,
        "estimated_level": level, "skill_breakdown": by_skill,
        "assessed_skills": assessed_skills, "pending_skills": pending_skills, "note_zh": note,
    }

