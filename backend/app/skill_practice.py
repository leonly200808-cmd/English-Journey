"""Focused practice for the seven independently tracked English skills.

Question selection and scoring are deterministic and local. Mastery is evidence-based:
one correct answer never marks a skill as mastered.
"""
from __future__ import annotations

from typing import Any

SKILLS = {
    "vocabulary": "词汇",
    "grammar": "语法",
    "listening": "听力",
    "speaking": "口语",
    "reading": "阅读",
    "writing": "写作",
    "pronunciation": "发音",
}

BANK: dict[str, list[dict[str, Any]]] = {
    "vocabulary": [
        {"id": "vocab-cafe-01", "level": "A1", "kind": "choice", "prompt": "At a café, you order a cup of _____.", "options": ["coffee", "window", "quiet"], "answer": "coffee", "feedback_zh": "coffee 是“咖啡”。"},
        {"id": "vocab-travel-01", "level": "A2", "kind": "choice", "prompt": "A return ticket takes you there and _____.", "options": ["back", "early", "quiet"], "answer": "back", "feedback_zh": "there and back 表示“往返”。"},
        {"id": "vocab-study-01", "level": "B1", "kind": "choice", "prompt": "If a task is challenging, it is _____.", "options": ["difficult but interesting", "already finished", "very cheap"], "answer": "difficult but interesting", "feedback_zh": "challenging 表示有挑战性的。"},
    ],
    "grammar": [
        {"id": "grammar-a1-01", "level": "A1", "kind": "choice", "prompt": "She _____ a student.", "options": ["am", "is", "are"], "answer": "is", "feedback_zh": "主语 she 是第三人称单数，搭配 is。"},
        {"id": "grammar-a2-01", "level": "A2", "kind": "choice", "prompt": "Yesterday, we _____ to the library.", "options": ["go", "went", "going"], "answer": "went", "feedback_zh": "Yesterday 表示过去，go 的过去式是 went。"},
        {"id": "grammar-b1-01", "level": "B1", "kind": "choice", "prompt": "If I _____ more time, I would join you.", "options": ["have", "had", "will have"], "answer": "had", "feedback_zh": "第二条件句常用 If + 过去式，主句用 would。"},
    ],
    "listening": [
        {"id": "listen-a1-01", "level": "A1", "kind": "listen_choice", "prompt": "Listen and choose what Emma wants.", "audio_text": "I'd like a cup of tea, please.", "options": ["A cup of tea", "A cup of coffee", "A glass of water"], "answer": "A cup of tea", "feedback_zh": "I'd like a cup of tea 意思是“我想要一杯茶”。"},
        {"id": "listen-a2-01", "level": "A2", "kind": "listen_choice", "prompt": "Listen and choose the departure time.", "audio_text": "The train leaves at half past ten.", "options": ["10:15", "10:30", "10:45"], "answer": "10:30", "feedback_zh": "half past ten 是十点半。"},
        {"id": "listen-b1-01", "level": "B1", "kind": "listen_choice", "prompt": "Listen and identify why the meeting changed.", "audio_text": "We moved the meeting indoors because the weather is expected to get worse.", "options": ["The room was unavailable", "Bad weather is expected", "The meeting finished early"], "answer": "Bad weather is expected", "feedback_zh": "because 后面说明原因：预计天气会变差。"},
    ],
    "speaking": [
        {"id": "speak-a1-01", "level": "A1", "kind": "speak_choice", "prompt": "You meet Emma. Choose a simple greeting.", "options": ["Hello, Emma.", "Yesterday Emma.", "I am greeting."], "answer": "Hello, Emma.", "feedback_zh": "初次见面或打招呼可以说 Hello, Emma."},
        {"id": "speak-a2-01", "level": "A2", "kind": "speak_choice", "prompt": "You want to ask for the menu politely.", "options": ["Can I see the menu, please?", "I menu see.", "Give menu."], "answer": "Can I see the menu, please?", "feedback_zh": "Can I…? 加 please 是常见的礼貌请求。"},
        {"id": "speak-b1-01", "level": "B1", "kind": "speak_choice", "prompt": "Your friend suggests a plan you like. Choose a natural response.", "options": ["That sounds good to me. What time shall we meet?", "I am sound good.", "Yesterday is plan."], "answer": "That sounds good to me. What time shall we meet?", "feedback_zh": "先表达赞同，再追问时间，交流更自然。"},
    ],
    "reading": [
        {"id": "read-a1-01", "level": "A1", "kind": "read_choice", "prompt": "Read: “The café opens at nine.” When does it open?", "options": ["8:00", "9:00", "10:00"], "answer": "9:00", "feedback_zh": "opens at nine 表示九点营业。"},
        {"id": "read-a2-01", "level": "A2", "kind": "read_choice", "prompt": "Read: “Please return your books by Friday.” What must you do?", "options": ["Buy the books", "Return the books before or on Friday", "Keep the books for a month"], "answer": "Return the books before or on Friday", "feedback_zh": "by Friday 表示最迟在星期五之前/当天完成。"},
        {"id": "read-b1-01", "level": "B1", "kind": "read_choice", "prompt": "Read: “Although the journey was tiring, the views made it worthwhile.” Why was the journey worthwhile?", "options": ["The views were beautiful", "It was very short", "There was no travel"], "answer": "The views were beautiful", "feedback_zh": "Although 引出让步；真正说明值得的是后半句：风景很好。"},
    ],
    "writing": [
        {"id": "write-a1-01", "level": "A1", "kind": "write_text", "prompt": "Write a simple sentence to say your name. Example pattern: My name is …", "accepted": ["my name is leon", "my name is emma"], "feedback_zh": "可以用 My name is… 介绍自己的名字。"},
        {"id": "write-a2-01", "level": "A2", "kind": "write_text", "prompt": "Write one sentence about what you did yesterday. Use “Yesterday, I…”.", "accepted": ["yesterday i went to the library", "yesterday i watched a film", "yesterday i worked"], "feedback_zh": "描述昨天的事情，注意使用动词过去式。"},
        {"id": "write-b1-01", "level": "B1", "kind": "write_text", "prompt": "Write one sentence explaining why you enjoy learning English. Use “because”.", "accepted": ["i enjoy learning english because it helps me communicate", "i enjoy learning english because i want to travel", "i enjoy learning english because it is useful"], "feedback_zh": "because 后面补充原因；先把句子写完整、表达清楚。"},
    ],
    "pronunciation": [
        {"id": "pron-a1-01", "level": "A1", "kind": "repeat", "prompt": "Listen, then repeat: “Hello, Emma.”", "audio_text": "Hello, Emma.", "answer": "Hello, Emma.", "feedback_zh": "先听清 Hello，再自然地说出 Emma。当前版本记录跟读完成情况，尚不对音素准确度打分。"},
        {"id": "pron-a2-01", "level": "A2", "kind": "repeat", "prompt": "Listen, then repeat: “Could I have a cup of tea?”", "audio_text": "Could I have a cup of tea?", "answer": "Could I have a cup of tea?", "feedback_zh": "注意 Could I 的连读，以及 tea 的清晰收尾。当前版本记录跟读完成情况，尚不对音素准确度打分。"},
        {"id": "pron-b1-01", "level": "B1", "kind": "repeat", "prompt": "Listen, then repeat: “I'd rather meet a little later.”", "audio_text": "I'd rather meet a little later.", "answer": "I'd rather meet a little later.", "feedback_zh": "注意 rather 和 later 的重音与节奏。当前版本记录跟读完成情况，尚不对音素准确度打分。"},
    ],
}


def skill_snapshot(skill: str, diagnostic: dict[str, Any] | None, evidence: list[dict[str, Any]]) -> dict[str, Any]:
    """Estimate a per-skill level from diagnostic and dated practice evidence."""
    initial = (diagnostic or {}).get("skill_breakdown", {}).get(skill, {})
    initial_total = int(initial.get("total", 0))
    initial_correct = int(initial.get("correct", 0))
    attempts = [item for item in evidence if item.get("skill") == skill][-12:]
    recent_total = len(attempts)
    recent_correct = sum(bool(item.get("correct")) for item in attempts)
    # Give the placement result at most two votes; practice gradually carries more weight.
    weight = min(initial_total, 2)
    total = weight + recent_total
    accuracy = ((initial_correct / initial_total * weight if initial_total else 0) + recent_correct) / total if total else None
    if total < 3:
        level = "待评估"
        status = "证据不足"
    elif accuracy is not None and accuracy >= 0.85 and total >= 6:
        level = "B1"
        status = "表现稳定，尝试更高挑战"
    elif accuracy is not None and accuracy >= 0.65:
        level = "A2"
        status = "正在建立熟练度"
    else:
        level = "A1"
        status = "建议重点练习"
    return {
        "skill": skill,
        "label_zh": SKILLS[skill],
        "estimated_level": level,
        "accuracy": round(accuracy * 100) if accuracy is not None else None,
        "evidence_count": total,
        "practice_attempts": recent_total,
        "status_zh": status,
    }


def recommended_level(snapshot: dict[str, Any]) -> str:
    level = snapshot["estimated_level"]
    return level if level in {"A1", "A2", "B1"} else "A1"


def build_practice(skill: str, snapshot: dict[str, Any], evidence: list[dict[str, Any]]) -> dict[str, Any]:
    if skill not in BANK:
        raise KeyError("不支持的专项能力")
    level = recommended_level(snapshot)
    candidates = [item for item in BANK[skill] if item["level"] == level]
    item = candidates[0] if candidates else BANK[skill][0]
    public = {key: value for key, value in item.items() if key not in {"answer", "accepted"}}
    return {
        "skill": skill,
        "skill_zh": SKILLS[skill],
        "level": level,
        "level_reason_zh": "根据这项能力的诊断结果和近期练习表现动态选择；证据不足时先从基础任务开始。",
        "item": public,
        "mastery": snapshot,
        "mastery_rule_zh": "至少结合多次练习与不同情境的表现判断；单次答对不会直接判定掌握。",
    }


def evaluate(skill: str, item_id: str, answer: str) -> dict[str, Any]:
    if skill not in BANK:
        raise KeyError("不支持的专项能力")
    item = next((entry for entry in BANK[skill] if entry["id"] == item_id), None)
    if item is None:
        raise KeyError("专项练习题目不存在")
    normalized = " ".join(answer.casefold().strip().split())
    if not normalized:
        raise ValueError("请先完成这道练习")
    if item["kind"] == "write_text":
        correct = normalized in item["accepted"]
    elif item["kind"] == "repeat":
        # The client must explicitly submit the completed repeat action.
        correct = normalized in {"completed", "done", "已跟读"}
    else:
        correct = normalized == item["answer"].casefold()
    return {
        "correct": correct,
        "feedback_zh": item["feedback_zh"] if correct else "没关系，我们再试一次。先看清题目中的关键词，再慢慢完成。",
        "correct_answer": item.get("answer", item.get("accepted", [""])[0] if item["kind"] == "write_text" else ""),
        "skill": skill,
    }
