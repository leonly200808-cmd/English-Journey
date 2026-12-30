"""A transparent adaptive plan based on placement and observed practice."""
from __future__ import annotations

from typing import Any

from . import skill_practice

SKILL_NAMES = {
    "vocabulary": "词汇",
    "grammar": "语法",
    "reading": "阅读",
    "speaking": "口语",
    "listening": "听力",
    "writing": "写作",
    "pronunciation": "发音",
}


def build_plan(diagnostic_result: dict[str, Any] | None, evidence: list[dict[str, Any]], goal_minutes: int = 60) -> dict[str, Any]:
    """Blend placement signals with real attempts; avoid overreacting to one answer."""
    # Pronunciation completion is not an accuracy observation until genuine audio
    # assessment exists. Unknown skill labels are ignored rather than guessed as speaking.
    measurable_skills = set(SKILL_NAMES) - {"pronunciation"}
    scores: dict[str, dict[str, int]] = {}
    if diagnostic_result:
        for skill, values in diagnostic_result.get("skill_breakdown", {}).items():
            if skill not in measurable_skills:
                continue
            scores[skill] = {
                "correct": int(values.get("correct", 0)),
                "total": int(values.get("total", 0)),
            }

    scored_evidence = [
        item for item in evidence
        if item.get("skill") in measurable_skills and isinstance(item.get("correct"), bool)
    ]
    recent = scored_evidence[-30:]
    behavior: dict[str, dict[str, int]] = {}
    for item in recent:
        skill = item["skill"]
        bucket = behavior.setdefault(skill, {"correct": 0, "total": 0})
        bucket["total"] += 1
        bucket["correct"] += int(item["correct"])

    combined: list[tuple[str, float, int]] = []
    for skill in set(scores) | set(behavior):
        initial = scores.get(skill, {"correct": 0, "total": 0})
        observed = behavior.get(skill, {"correct": 0, "total": 0})
        # Placement has a small fixed weight; repeated real practice gradually dominates.
        initial_weight = min(initial["total"], 3)
        observed_weight = observed["total"]
        total_weight = initial_weight + observed_weight
        if total_weight:
            accuracy = (initial["correct"] / max(initial["total"], 1) * initial_weight
                        + observed["correct"]) / total_weight
            combined.append((skill, accuracy, observed["total"]))

    combined.sort(key=lambda item: (item[1], -item[2], item[0]))
    focus = combined[0][0] if combined else "speaking"
    focus_name = SKILL_NAMES.get(focus, focus)
    has_diagnostic = bool(diagnostic_result)
    level = diagnostic_result.get("estimated_level", "待诊断") if diagnostic_result else "待诊断"
    attempts = len(scored_evidence)
    if not has_diagnostic:
        explanation = "先完成英语起点诊断，Emma 才能判断从哪里开始最合适。"
        next_step = "完成起点诊断"
    elif attempts < 3:
        explanation = f"初步估测为 {level}。接下来通过更多真实情境练习，验证诊断是否准确。"
        next_step = f"继续完成情境练习，重点观察{focus_name}"
    else:
        explanation = f"结合初始诊断和最近 {len(recent)} 次练习，当前优先巩固{focus_name}。系统会随着新表现调整重点。"
        next_step = f"进行一组{focus_name}强化练习"

    priority_skills = [
        {"skill": skill, "label_zh": SKILL_NAMES.get(skill, skill),
         "estimated_accuracy": round(accuracy * 100), "evidence_count": observed,
         "basis": "初始诊断 + 实际练习表现" if observed else "初始诊断"}
        for skill, accuracy, observed in combined
    ]
    daily_goal = max(15, min(int(goal_minutes), 180))
    base_minutes = [20, 15, 15, 10]
    raw_minutes = [daily_goal * value / 60 for value in base_minutes]
    allocated = [int(value) for value in raw_minutes]
    for index in sorted(range(len(raw_minutes)), key=lambda item: raw_minutes[item] - allocated[item], reverse=True)[:daily_goal - sum(allocated)]:
        allocated[index] += 1
    weak_skills = [item["skill"] for item in priority_skills[:2]] or [focus]
    daily_blocks = [
        {"minutes": allocated[0], "focus": "真实情境表达", "skills": ["speaking", "listening"]},
        {"minutes": allocated[1], "focus": "薄弱点强化", "skills": weak_skills},
        {"minutes": allocated[2], "focus": "听辨与跟读", "skills": ["listening", "pronunciation"]},
        {"minutes": allocated[3], "focus": "阅读与简短表达", "skills": ["reading", "writing"]},
    ]
    skill_mastery = [
        skill_practice.skill_snapshot(skill, diagnostic_result, evidence)
        for skill in skill_practice.SKILLS
    ]
    return {
        "priority_skills": priority_skills,
        "skill_mastery": skill_mastery,
        "daily_blocks": daily_blocks,
        "adaptive": True,
        "note_zh": "优先级会随着可评分的诊断和练习表现持续调整；跟读完成不冒充发音准确度，发音能力仍待真实语音评估。",
        "estimated_level": level,
        "has_diagnostic": has_diagnostic,
        "observed_attempts": attempts,
        "focus_skill": focus,
        "focus_skill_zh": focus_name,
        "focus_accuracy": round(combined[0][1] * 100) if combined else None,
        "explanation_zh": explanation,
        "next_step_zh": next_step,
        "daily_goal_minutes": daily_goal,
        "daily_structure": [
            {"minutes": block["minutes"], "label": block["focus"],
             "description": " · ".join(SKILL_NAMES.get(skill, skill) for skill in block["skills"])}
            for block in daily_blocks
        ],
        "signals": [
            {"skill": skill, "skill_zh": SKILL_NAMES.get(skill, skill),
             "correct": values["correct"], "total": values["total"]}
            for skill, values in sorted(scores.items())
        ],
    }
