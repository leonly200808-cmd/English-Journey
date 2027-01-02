"""Transparent adaptive learning plan from placement and verified learning behaviour."""
from __future__ import annotations

from datetime import datetime, timezone
from math import ceil, floor
from typing import Any

from . import skill_practice

SKILL_NAMES = {
    "vocabulary": "词汇", "grammar": "语法", "reading": "阅读",
    "speaking": "口语", "listening": "听力", "writing": "写作",
    "pronunciation": "发音",
}


def choose_scenario(
    scenarios: list[dict[str, Any]],
    plan: dict[str, Any],
    evidence: list[dict[str, Any]],
) -> str | None:
    """Choose an unfinished scene that practises current priorities without repeating blindly."""
    if not scenarios:
        return None
    focus = str(plan.get("focus_skill") or "")
    priority = {
        str(item.get("skill")): index
        for index, item in enumerate(plan.get("priority_skills", []))
        if item.get("skill") in SKILL_NAMES
    }
    usage: dict[str, int] = {}
    last_seen: dict[str, int] = {}
    for index, item in enumerate(evidence):
        scene_id = str(item.get("scenario_id") or "")
        usage[scene_id] = usage.get(scene_id, 0) + 1
        last_seen[scene_id] = index

    def rank(scene: dict[str, Any]) -> tuple[int, int, int, int, str]:
        scene_id = str(scene.get("id") or "")
        skills = set(scene.get("skills") or [])
        focus_match = 1 if focus and focus in skills else 0
        priority_score = sum(max(0, 4 - priority[skill]) for skill in skills if skill in priority)
        # Prefer less-used scenes; when equally used, prefer the one not seen recently.
        return (-focus_match, -priority_score, usage.get(scene_id, 0), -last_seen.get(scene_id, -1), scene_id)

    return str(sorted(scenarios, key=rank)[0]["id"])


def _age_weight(item: dict[str, Any], now: datetime) -> float:
    """Recent evidence matters more, but older evidence fades gradually rather than vanishing."""
    raw = item.get("created_at")
    if not raw:
        return 0.65
    try:
        created = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        age_days = max(0.0, (now - created.astimezone(timezone.utc)).total_seconds() / 86400)
        return max(0.25, 1.0 - age_days / 45.0)
    except (TypeError, ValueError):
        return 0.65


def build_plan(
    diagnostic_result: dict[str, Any] | None,
    evidence: list[dict[str, Any]],
    goal_minutes: int = 60,
    *,
    review_due_count: int = 0,
    study_minutes_today: float = 0,
) -> dict[str, Any]:
    """Blend placement with recent, verified attempts; avoid overreacting to one answer."""
    now = datetime.now(timezone.utc)
    placement: dict[str, dict[str, int]] = {}
    if diagnostic_result:
        for skill, values in diagnostic_result.get("skill_breakdown", {}).items():
            if skill in SKILL_NAMES:
                placement[skill] = {
                    "correct": int(values.get("correct", 0)),
                    "total": int(values.get("total", 0)),
                }

    # Limit to recent evidence and ignore unscored/uncertain events.
    recent = evidence[-60:]
    behavior: dict[str, dict[str, float]] = {}
    verified_count = 0
    for item in recent:
        skill = item.get("skill")
        if skill not in SKILL_NAMES:
            continue
        if skill in {"speaking", "writing"}:
            expected_modality = "spoken" if skill == "speaking" else "written"
            if skill_practice.evidence_modality(item) != expected_modality:
                continue
        if skill == "pronunciation":
            assessment = item.get("pronunciation")
            if (
                not isinstance(assessment, dict)
                or assessment.get("reliable") is not True
                or not isinstance(assessment.get("score"), (int, float))
                or not 0 <= float(assessment["score"]) <= 100
            ):
                continue
            observed_result = float(assessment["score"]) / 100
        else:
            if item.get("correct") not in (True, False):
                continue
            observed_result = float(item["correct"])
        weight = _age_weight(item, now)
        bucket = behavior.setdefault(skill, {"correct": 0.0, "total": 0.0, "count": 0})
        bucket["total"] += weight
        bucket["correct"] += weight * observed_result
        bucket["count"] += 1
        verified_count += 1

    combined: list[tuple[str, float, int, int]] = []
    for skill in set(placement) | set(behavior):
        initial = placement.get(skill, {"correct": 0, "total": 0})
        observed = behavior.get(skill, {"correct": 0.0, "total": 0.0, "count": 0})
        # Placement is a starting prior capped at three attempts; actual behaviour
        # progressively becomes the stronger signal.
        prior_weight = min(initial["total"], 3) * 0.75
        observed_weight = float(observed["total"])
        total_weight = prior_weight + observed_weight
        if total_weight:
            accuracy = (
                (initial["correct"] / max(initial["total"], 1)) * prior_weight
                + float(observed["correct"])
            ) / total_weight
            combined.append((skill, accuracy, int(observed["count"]), int(initial["total"])))

    combined.sort(key=lambda item: (item[1], -item[2], item[0]))
    weak_focus = combined[0][0] if combined else "speaking"
    daily_goal = max(15, min(int(goal_minutes), 180))
    studied_today_exact = max(0.0, float(study_minutes_today))
    # Use the exact accumulated time for goal decisions. The public display is
    # rounded down to one decimal so it never appears complete prematurely.
    studied_today = floor(studied_today_exact * 10) / 10
    remaining_goal = max(0, int(ceil(max(0.0, daily_goal - studied_today_exact))))
    # Due vocabulary reviews get their own first block; they must not overwrite
    # the independently observed weakest skill shown as the learner's main focus.
    focus = weak_focus
    focus_name = SKILL_NAMES[focus]
    has_diagnostic = bool(diagnostic_result)
    level = diagnostic_result.get("estimated_level", "待诊断") if diagnostic_result else "待诊断"

    if not has_diagnostic:
        explanation = "先完成英语起点诊断，再用真实练习逐步校准；现在不会凭空给你定等级。"
        next_step = "完成起点诊断"
    elif remaining_goal == 0:
        explanation = f"今天已经完成约 {int(studied_today)} 分钟学习，达到每日 {daily_goal} 分钟目标。到期复习仍会保留，但不会再给你安排额外的必做时长。"
        next_step = "今日目标已完成，可自由选择学习内容"
    elif review_due_count:
        explanation = f"今天有 {review_due_count} 个词到期需要回忆。先完成少量间隔复习，再进入{SKILL_NAMES[weak_focus]}练习。"
        next_step = "先复习到期词汇，再继续情境学习"
    elif verified_count < 5:
        explanation = f"初步参考为 {level}。目前只有 {verified_count} 条可验证练习证据，系统会继续观察，不急着下结论。"
        next_step = f"继续情境练习，观察{SKILL_NAMES[weak_focus]}"
    else:
        explanation = f"结合起点诊断和最近 {verified_count} 条有效练习证据，目前优先加强{SKILL_NAMES[weak_focus]}。后续会根据新表现调整。"
        next_step = f"进行一组{SKILL_NAMES[weak_focus]}强化练习"

    priority_skills = [
        {
            "skill": skill, "label_zh": SKILL_NAMES[skill],
            "estimated_accuracy": round(accuracy * 100),
            "evidence_count": observed, "diagnostic_count": diagnostic_count,
            "basis": "起点诊断 + 近期有效练习" if observed else "起点诊断",
        }
        for skill, accuracy, observed, diagnostic_count in combined
    ]

    # A plan is a remaining-time recommendation, not a fresh full-hour assignment
    # every time the learner opens the app. Never let elapsed time create extra work.
    # Due retrieval gets priority, but it must fit inside the remaining daily budget.
    review_minutes = min(remaining_goal, 15, max(0, review_due_count * 2)) if has_diagnostic else 0
    remaining = max(0, remaining_goal - review_minutes)
    # Shift the remaining-time mix towards the weakest evidenced skill family.
    # Oral communication remains the foundation, while literacy and pronunciation
    # receive more time when their own verified evidence shows they need it.
    if focus in {"speaking", "listening"}:
        weights = (0.45, 0.25, 0.20, 0.10)
    elif focus == "pronunciation":
        weights = (0.40, 0.25, 0.25, 0.10)
    elif focus in {"reading", "writing"}:
        weights = (0.35, 0.30, 0.10, 0.25)
    elif focus in {"grammar", "vocabulary"}:
        weights = (0.40, 0.35, 0.10, 0.15)
    else:
        weights = (0.40, 0.25, 0.20, 0.15)
    blocks_raw = [
        (weights[0], "真实情境交流", ["speaking", "listening"]),
        (weights[1], "薄弱点强化", [weak_focus]),
        (weights[2], "听辨与表达迁移", ["listening", "pronunciation"]),
        (weights[3], "阅读与简短表达", ["reading", "writing"]),
    ] if has_diagnostic and remaining > 0 else []
    # Largest-remainder allocation keeps short plans usable: no zero-minute
    # activities are shown, and all integer minutes still add up exactly.
    allocations = [
        {
            "minutes": int(remaining * weight),
            "fraction": remaining * weight - int(remaining * weight),
            "focus": label,
            "skills": skills,
        }
        for weight, label, skills in blocks_raw
    ]
    leftover = remaining - sum(item["minutes"] for item in allocations)
    for item in sorted(allocations, key=lambda value: value["fraction"], reverse=True)[:leftover]:
        item["minutes"] += 1
    blocks = [
        {"minutes": item["minutes"], "focus": item["focus"], "skills": item["skills"]}
        for item in allocations if item["minutes"] > 0
    ]
    if review_minutes:
        blocks.insert(0, {"minutes": review_minutes, "focus": "到期词汇回忆", "skills": ["vocabulary"]})

    skill_mastery = [
        skill_practice.skill_snapshot(skill, diagnostic_result, evidence)
        for skill in skill_practice.SKILLS
    ]
    return {
        "priority_skills": priority_skills,
        "skill_mastery": skill_mastery,
        "daily_blocks": blocks,
        "adaptive": True,
        "note_zh": "计划依据起点诊断、近期有效练习和到期复习动态调整。实际学习时长只统计前台学习会话；目标是参考，不是硬性要求。",
        "estimated_level": level,
        "has_diagnostic": has_diagnostic,
        "observed_attempts": verified_count,
        "focus_skill": focus,
        "focus_skill_zh": focus_name,
        "focus_accuracy": round(next((item[1] for item in combined if item[0] == weak_focus), 0) * 100) if combined else None,
        "explanation_zh": explanation,
        "next_step_zh": next_step,
        "daily_goal_minutes": daily_goal,
        "study_minutes_today": studied_today,
        "remaining_minutes_today": remaining_goal,
        "planned_minutes_today": sum(block["minutes"] for block in blocks),
        "review_due_count": max(0, int(review_due_count)),
        "daily_structure": [
            {"minutes": block["minutes"], "label": block["focus"],
             "description": " · ".join(SKILL_NAMES.get(skill, skill) for skill in block["skills"])}
            for block in blocks
        ],
        "signals": [
            {"skill": skill, "skill_zh": SKILL_NAMES[skill],
             "correct": values["correct"], "total": values["total"]}
            for skill, values in sorted(placement.items())
        ],
    }
