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

PRONUNCIATION_TARGETS: dict[str, dict[str, str]] = {
    "θ": {"id": "pron-target-think", "word": "think", "tip_zh": "舌尖轻触上下齿之间，让气流轻轻通过。"},
    "ð": {"id": "pron-target-this", "word": "this", "tip_zh": "舌尖轻触齿间，并让声带振动。"},
    "r": {"id": "pron-target-red", "word": "red", "tip_zh": "舌尖不要顶住上齿龈，保持自然卷舌或后缩。"},
    "l": {"id": "pron-target-light", "word": "light", "tip_zh": "舌尖轻触上齿龈，保持清晰的舌边音。"},
    "v": {"id": "pron-target-very", "word": "very", "tip_zh": "上齿轻触下唇，让声带振动。"},
    "w": {"id": "pron-target-water", "word": "water", "tip_zh": "双唇先收圆，再自然打开，不要用 /v/ 代替。"},
    "æ": {"id": "pron-target-cat", "word": "cat", "tip_zh": "嘴巴打开一些，舌位较低，短促发出元音。"},
    "ɪ": {"id": "pron-target-sit", "word": "sit", "tip_zh": "发音短而放松，不要拉成长音 /iː/。"},
}


BANK: dict[str, list[dict[str, Any]]] = {
    "vocabulary": [
        {"id": "vocab-cafe-01", "level": "A1", "kind": "choice", "prompt": "At a café, you order a cup of _____.", "options": ["coffee", "window", "quiet"], "answer": "coffee", "feedback_zh": "coffee 是“咖啡”。"},
        {"id": "vocab-home-01", "level": "A1", "kind": "choice", "prompt": "Could I have a _____ of water?", "options": ["glass", "chair", "train"], "answer": "glass", "feedback_zh": "a glass of water 是“一杯水”。"},
        {"id": "vocab-travel-01", "level": "A2", "kind": "choice", "prompt": "A return ticket takes you there and _____.", "options": ["back", "early", "quiet"], "answer": "back", "feedback_zh": "there and back 表示“往返”。"},
        {"id": "vocab-study-01", "level": "B1", "kind": "choice", "prompt": "If a task is challenging, it is _____.", "options": ["difficult but interesting", "already finished", "very cheap"], "answer": "difficult but interesting", "feedback_zh": "challenging 表示有挑战性的。"},
        {"id": "vocab-b2-01", "level": "B2", "kind": "choice", "prompt": "The committee rejected the proposal because it was not financially _____.", "options": ["viable", "fragile", "temporary"], "answer": "viable", "feedback_zh": "financially viable 表示在财务上可行。"},
        {"id": "vocab-c1-01", "level": "C1", "kind": "choice", "prompt": "Her analysis was persuasive because it was both rigorous and _____.", "options": ["nuanced", "ordinary", "accidental"], "answer": "nuanced", "feedback_zh": "nuanced 表示细致、有层次，能体现复杂差异。"},
    ],
    "grammar": [
        {"id": "grammar-a1-01", "level": "A1", "kind": "choice", "prompt": "She _____ a student.", "options": ["am", "is", "are"], "answer": "is", "feedback_zh": "主语 she 是第三人称单数，搭配 is。"},
        {"id": "grammar-a1-02", "level": "A1", "kind": "choice", "prompt": "They _____ from Cambridge.", "options": ["is", "am", "are"], "answer": "are", "feedback_zh": "主语 they 是复数，搭配 are。"},
        {"id": "grammar-a2-01", "level": "A2", "kind": "choice", "prompt": "Yesterday, we _____ to the library.", "options": ["go", "went", "going"], "answer": "went", "feedback_zh": "Yesterday 表示过去，go 的过去式是 went。"},
        {"id": "grammar-b1-01", "level": "B1", "kind": "choice", "prompt": "If I _____ more time, I would join you.", "options": ["have", "had", "will have"], "answer": "had", "feedback_zh": "第二条件句常用 If + 过去式，主句用 would。"},
        {"id": "grammar-b2-01", "level": "B2", "kind": "choice", "prompt": "Rarely _____ such a compelling explanation.", "options": ["I have heard", "have I heard", "I heard"], "answer": "have I heard", "feedback_zh": "否定副词 Rarely 位于句首时，主句使用部分倒装。"},
        {"id": "grammar-c1-01", "level": "C1", "kind": "choice", "prompt": "It is essential that every participant _____ informed of the change.", "options": ["is", "be", "was"], "answer": "be", "feedback_zh": "essential that 后的正式建议/要求语境可使用虚拟语气原形 be。"},
    ],
    "listening": [
        {"id": "listen-a1-01", "level": "A1", "kind": "listen_choice", "prompt": "Listen and choose what Emma wants.", "audio_text": "I'd like a cup of tea, please.", "options": ["A cup of tea", "A cup of coffee", "A glass of water"], "answer": "A cup of tea", "feedback_zh": "I'd like a cup of tea 意思是“我想要一杯茶”。"},
        {"id": "listen-a1-02", "level": "A1", "kind": "listen_choice", "prompt": "Listen and choose when the library closes.", "audio_text": "The library closes at six o'clock.", "options": ["5:00", "6:00", "7:00"], "answer": "6:00", "feedback_zh": "at six o'clock 表示六点。"},
        {"id": "listen-a2-01", "level": "A2", "kind": "listen_choice", "prompt": "Listen and choose the departure time.", "audio_text": "The train leaves at half past ten.", "options": ["10:15", "10:30", "10:45"], "answer": "10:30", "feedback_zh": "half past ten 是十点半。"},
        {"id": "listen-b1-01", "level": "B1", "kind": "listen_choice", "prompt": "Listen and identify why the meeting changed.", "audio_text": "We moved the meeting indoors because the weather is expected to get worse.", "options": ["The room was unavailable", "Bad weather is expected", "The meeting finished early"], "answer": "Bad weather is expected", "feedback_zh": "because 后面说明原因：预计天气会变差。"},
        {"id": "listen-b2-01", "level": "B2", "kind": "listen_choice", "prompt": "Listen and identify the speaker’s main reservation.", "audio_text": "I can see why the proposal is attractive, but I’m not convinced we’ve allowed enough time to test it properly.", "options": ["The idea is too expensive", "There may not be enough testing time", "The team dislikes the proposal"], "answer": "There may not be enough testing time", "feedback_zh": "说话者认可方案有吸引力，但主要担心测试时间不足。"},
        {"id": "listen-c1-01", "level": "C1", "kind": "listen_choice", "prompt": "Listen and identify what the speaker implies.", "audio_text": "While the results are encouraging, it would be premature to treat them as conclusive until the study has been replicated.", "options": ["The results should be ignored", "More independent confirmation is needed", "The study has already been repeated"], "answer": "More independent confirmation is needed", "feedback_zh": "encouraging 不等于 conclusively proven；说话者强调还需要重复验证。"},
    ],
    "speaking": [
        {"id": "speak-a1-01", "level": "A1", "kind": "speak_response", "prompt": "You meet Emma. Say a simple greeting.", "answer": "Hello, Emma.", "audio_text": "Hello, Emma.", "accepted": ["hello emma", "hi emma", "hello", "hi"], "feedback_zh": "打招呼可以说 Hello, Emma. 或 Hi, Emma."},
        {"id": "speak-a1-02", "level": "A1", "kind": "speak_response", "prompt": "You do not understand Emma. Ask her politely to repeat.", "answer": "Could you say that again, please?", "audio_text": "Could you say that again, please?", "accepted": ["could you say that again please", "could you repeat that please", "please say that again"], "feedback_zh": "可以礼貌地说 Could you say that again, please."},
        {"id": "speak-a2-01", "level": "A2", "kind": "speak_response", "prompt": "You want to ask for the menu politely. Say your request.", "answer": "Can I see the menu, please?", "audio_text": "Can I see the menu, please?", "accepted": ["can i see the menu please", "could i see the menu please", "may i see the menu please"], "feedback_zh": "Can I…? 加 please 是常见的礼貌请求。"},
        {"id": "speak-b1-01", "level": "B1", "kind": "speak_response", "prompt": "Your friend suggests a plan you like. Respond naturally and ask about the time.", "answer": "That sounds good to me. What time shall we meet?", "audio_text": "That sounds good to me. What time shall we meet?", "accepted": ["that sounds good to me what time shall we meet", "sounds good what time shall we meet", "great what time shall we meet"], "feedback_zh": "先表达赞同，再追问时间，交流更自然。"},
        {"id": "speak-b2-01", "level": "B2", "kind": "speak_response", "prompt": "You disagree with a colleague’s suggestion. Respond tactfully.", "answer": "I see your point, although I wonder whether we’ve considered the long-term impact.", "audio_text": "I see your point, although I wonder whether we’ve considered the long-term impact.", "accepted": ["i see your point although i wonder whether we have considered the long term impact", "i understand your point but we should consider the long term impact"], "feedback_zh": "先承认对方观点，再委婉提出不同考虑，语气更成熟。"},
        {"id": "speak-c1-01", "level": "C1", "kind": "speak_response", "prompt": "Qualify your agreement in a nuanced discussion.", "answer": "I’m broadly in favour, provided we remain mindful of the potential trade-offs.", "audio_text": "I’m broadly in favour, provided we remain mindful of the potential trade-offs.", "accepted": ["i am broadly in favour provided we remain mindful of the potential trade offs", "i broadly agree as long as we consider the potential trade offs"], "feedback_zh": "broadly in favour 表示总体赞同；provided 引出必要条件，表达更有层次。"},
    ],
    "reading": [
        {"id": "read-a1-01", "level": "A1", "kind": "read_choice", "prompt": "Read: “The café opens at nine.” When does it open?", "options": ["8:00", "9:00", "10:00"], "answer": "9:00", "feedback_zh": "opens at nine 表示九点营业。"},
        {"id": "read-a1-02", "level": "A1", "kind": "read_choice", "prompt": "Read: “Tom has two sisters.” How many sisters does Tom have?", "options": ["One", "Two", "Three"], "answer": "Two", "feedback_zh": "two 表示两个。"},
        {"id": "read-a2-01", "level": "A2", "kind": "read_choice", "prompt": "Read: “Please return your books by Friday.” What must you do?", "options": ["Buy the books", "Return the books before or on Friday", "Keep the books for a month"], "answer": "Return the books before or on Friday", "feedback_zh": "by Friday 表示最迟在星期五之前/当天完成。"},
        {"id": "read-b1-01", "level": "B1", "kind": "read_choice", "prompt": "Read: “Although the journey was tiring, the views made it worthwhile.” Why was the journey worthwhile?", "options": ["The views were beautiful", "It was very short", "There was no travel"], "answer": "The views were beautiful", "feedback_zh": "Although 引出让步；真正说明值得的是后半句：风景很好。"},
        {"id": "read-b2-01", "level": "B2", "kind": "read_choice", "prompt": "Read: “The new policy reduced waiting times, though its impact was less pronounced in rural areas.” What is the main qualification?", "options": ["The policy had no effect", "The improvement was not equally strong everywhere", "Rural areas had shorter waits before"], "answer": "The improvement was not equally strong everywhere", "feedback_zh": "less pronounced 表示效果较不明显，作者在限定政策成效的范围。"},
        {"id": "read-c1-01", "level": "C1", "kind": "read_choice", "prompt": "Read: “Her silence was not an endorsement so much as a strategic refusal to legitimise the dispute.” What does this suggest?", "options": ["She supported the dispute", "She deliberately avoided giving it credibility", "She had not heard about it"], "answer": "She deliberately avoided giving it credibility", "feedback_zh": "not so much A as B 强调与其说是 A，不如说是 B；这里是刻意不赋予争端正当性。"},
    ],
    "writing": [
        {"id": "write-a1-01", "level": "A1", "kind": "write_text", "prompt": "Write a simple sentence to say your name. Example pattern: My name is …", "accepted": ["my name is leon", "my name is emma"], "feedback_zh": "可以用 My name is… 介绍自己的名字。"},
        {"id": "write-a1-02", "level": "A1", "kind": "write_text", "prompt": "Write a simple sentence to say where you live. Use “I live in…”.", "required_terms": ["i", "live"], "min_words": 4, "feedback_zh": "可以用 I live in… 介绍自己居住的地方。"},
        {"id": "write-a1-want-to-01", "level": "A1", "kind": "write_text", "prompt": "Write one sentence about something you want to do. Use “I want to…”.", "target_error_tag": "writing-want-to-infinitive", "feedback_zh": "表达“想做某事”时，用 want to + 动词原形，例如：I want to read this book。"},
        {"id": "write-a2-01", "level": "A2", "kind": "write_text", "prompt": "Write one sentence about what you did yesterday. Use “Yesterday, I…”.", "accepted": ["yesterday i went to the library", "yesterday i watched a film", "yesterday i worked"], "feedback_zh": "描述昨天的事情，注意使用动词过去式。"},
        {"id": "write-b1-01", "level": "B1", "kind": "write_text", "prompt": "Write one sentence explaining why you enjoy learning English. Use “because”.", "accepted": ["i enjoy learning english because it helps me communicate", "i enjoy learning english because i want to travel", "i enjoy learning english because it is useful"], "feedback_zh": "because 后面补充原因；先把句子写完整、表达清楚。"},
        {"id": "write-b2-01", "level": "B2", "kind": "write_text", "prompt": "Write one sentence that contrasts two ideas using “although”.", "target_error_tag": "writing-although-contrast", "required_terms": ["although"], "min_words": 8, "feedback_zh": "although 引导让步关系；确保句子包含两个有关联的部分。"},
        {"id": "write-c1-01", "level": "C1", "kind": "write_text", "prompt": "Write one sentence that presents a balanced contrast using “whereas”.", "target_error_tag": "writing-whereas-contrast", "required_terms": ["whereas"], "min_words": 10, "feedback_zh": "whereas 可用于清晰对照两个观点或事实，注意句子结构完整。"},
    ],
    "pronunciation": [
        {"id": "pron-a1-01", "level": "A1", "kind": "repeat", "prompt": "Listen, then repeat: “Hello, Emma.”", "audio_text": "Hello, Emma.", "answer": "Hello, Emma.", "feedback_zh": "先听清 Hello，再自然地说出 Emma。Emma 会根据这次录音分析英语音素，并用中文提示值得优先练习的声音。"},
        {"id": "pron-a1-02", "level": "A1", "kind": "repeat", "prompt": "Listen, then repeat: “Thank you very much.”", "audio_text": "Thank you very much.", "answer": "Thank you very much.", "feedback_zh": "注意 thank you 的连读和 very 的重音。Emma 会根据这次录音分析英语音素，并用中文提示值得优先练习的声音。"},
        {"id": "pron-a2-01", "level": "A2", "kind": "repeat", "prompt": "Listen, then repeat: “Could I have a cup of tea?”", "audio_text": "Could I have a cup of tea?", "answer": "Could I have a cup of tea?", "feedback_zh": "注意 Could I 的连读，以及 tea 的清晰收尾。Emma 会根据这次录音分析英语音素，并用中文提示值得优先练习的声音。"},
        {"id": "pron-b1-01", "level": "B1", "kind": "repeat", "prompt": "Listen, then repeat: “I'd rather meet a little later.”", "audio_text": "I'd rather meet a little later.", "answer": "I'd rather meet a little later.", "feedback_zh": "注意 rather 和 later 的重音与节奏。Emma 会根据这次录音分析英语音素，并用中文提示值得优先练习的声音。"},
        {"id": "pron-b2-01", "level": "B2", "kind": "repeat", "prompt": "Listen, then repeat with natural stress and linking: “What I find particularly interesting is how the two ideas complement each other.”", "audio_text": "What I find particularly interesting is how the two ideas complement each other.", "answer": "What I find particularly interesting is how the two ideas complement each other.", "feedback_zh": "注意 particularly、interesting、complement 的重音与意群节奏。Emma 会根据这次录音分析英语音素，并用中文提示值得优先练习的声音。"},
        {"id": "pron-c1-01", "level": "C1", "kind": "repeat", "prompt": "Listen, then repeat with clear thought groups: “Nevertheless, the evidence remains insufficient to support such a sweeping conclusion.”", "audio_text": "Nevertheless, the evidence remains insufficient to support such a sweeping conclusion.", "answer": "Nevertheless, the evidence remains insufficient to support such a sweeping conclusion.", "feedback_zh": "注意 nevertheless 的语调，以及 evidence、insufficient、conclusion 的重音。Emma 会根据这次录音分析英语音素，并用中文提示值得优先练习的声音。"},
    ],
}


def evidence_modality(record: dict[str, Any]) -> str:
    """Resolve whether an attempt measured speech, writing, or recognition."""
    explicit = record.get("modality")
    if explicit in {"spoken", "written", "recognition"}:
        return str(explicit)
    scenario_id = str(record.get("scenario_id") or "")
    task_id = str(record.get("task_id") or "")
    if scenario_id.startswith("focused-"):
        try:
            kind = get_item(str(record.get("skill") or ""), task_id)["kind"]
        except (KeyError, TypeError):
            return "unknown"
    else:
        from . import learning
        scenario = learning.find_scenario(scenario_id)
        task = next((item for item in scenario["tasks"] if item["id"] == task_id), None) if scenario else None
        kind = task.get("kind") if task else None
    if kind in {"spoken_response", "speak_response", "repeat"}:
        return "spoken"
    if kind in {"short_text", "write_text"}:
        return "written"
    if kind == "single_choice" or kind in {"choice", "listen_choice", "read_choice"}:
        return "recognition"
    return "unknown"


def active_error_evidence(evidence: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return unresolved writing errors; each new error resets cross-scene proof.

    A pattern is cleared only after two distinct transfer scenes succeed *after*
    its latest observed error. Older transfer successes can never clear a newer
    recurrence.
    """
    active_by_tag: dict[str, list[dict[str, Any]]] = {}
    successful_scenes: dict[str, set[str]] = {}

    for record in evidence:
        task_id = str(record.get("task_id") or "")
        is_written = (
            record.get("skill") == "writing"
            and evidence_modality(record) == "written"
        )
        if not is_written:
            continue

        if record.get("correct") is False:
            for raw_tag in record.get("error_tags", []):
                tag = str(raw_tag)
                if not tag:
                    continue
                active_by_tag.setdefault(tag, []).append(record)
                # A fresh recurrence means the learner must prove transfer again.
                successful_scenes[tag] = set()
            continue

        if record.get("correct") is True and task_id.startswith("transfer-"):
            tag = task_id.removeprefix("transfer-")
            if not active_by_tag.get(tag):
                continue
            scene = str(record.get("scenario_id") or "")
            if scene:
                scenes = successful_scenes.setdefault(tag, set())
                scenes.add(scene)
                if len(scenes) >= 2:
                    active_by_tag[tag] = []
                    successful_scenes[tag] = set()

    return [
        {**record, "_error_tag": tag}
        for tag, records in active_by_tag.items()
        for record in records
    ]

def has_reliable_pronunciation_score(assessment: Any) -> bool:
    """A pronunciation result is usable only when the complete analysis is explicitly reliable."""
    if not isinstance(assessment, dict) or assessment.get("reliable") is not True:
        return False
    score = assessment.get("score")
    return isinstance(score, (int, float)) and not isinstance(score, bool) and 0 <= float(score) <= 100


def skill_snapshot(skill: str, diagnostic: dict[str, Any] | None, evidence: list[dict[str, Any]]) -> dict[str, Any]:
    """Estimate each skill from evidence that actually measures that skill."""
    initial = (diagnostic or {}).get("skill_breakdown", {}).get(skill, {})
    initial_total = int(initial.get("total", 0))
    initial_correct = int(initial.get("correct", 0))
    skill_evidence = [
        item for item in evidence
        if item.get("skill") == skill and item.get("correct") in (True, False)
    ]
    if skill == "speaking":
        skill_evidence = [item for item in skill_evidence if evidence_modality(item) == "spoken"]
    elif skill == "writing":
        skill_evidence = [item for item in skill_evidence if evidence_modality(item) == "written"]
    elif skill == "pronunciation":
        # Finishing a repeat task is not proof of pronunciation accuracy.
        # Count only complete, reliable phoneme assessments with a numeric score.
        skill_evidence = [
            item for item in skill_evidence
            if has_reliable_pronunciation_score(item.get("pronunciation"))
        ]
    attempts = skill_evidence[-12:]
    recent_total = len(attempts)
    recent_correct = sum(bool(item.get("correct")) for item in attempts)
    # Give the placement result at most two votes; practice gradually carries more weight.
    weight = min(initial_total, 2)
    total = weight + recent_total
    accuracy = ((initial_correct / initial_total * weight if initial_total else 0) + recent_correct) / total if total else None
    if total < 3:
        provisional_level = (diagnostic or {}).get("estimated_level", "")
        if provisional_level in {"A1", "A2", "B1", "B2", "C1"}:
            level = provisional_level
            status = "暂按综合诊断选择练习，等待这项能力的独立证据"
        else:
            level = "待评估"
            status = "证据不足"
    elif accuracy is not None and accuracy >= 0.92 and total >= 12:
        level = "C1"
        status = "表现突出，进入高阶挑战"
    elif accuracy is not None and accuracy >= 0.88 and total >= 9:
        level = "B2"
        status = "表现稳定，进入进阶挑战"
    elif accuracy is not None and accuracy >= 0.85 and total >= 6:
        level = "B1"
        status = "表现稳定，尝试更高挑战"
    elif accuracy is not None and accuracy >= 0.65:
        level = "A2"
        status = "正在建立熟练度"
    else:
        level = "A1"
        status = "建议重点练习"
    measurement_note = ""
    if skill == "pronunciation":
        # Only reliable model assessments contribute to the pronunciation trend.
        pronunciation_scores = [
            float(item["pronunciation"]["score"])
            for item in attempts
            if isinstance(item.get("pronunciation"), dict)
            and item["pronunciation"].get("reliable")
            and item["pronunciation"].get("score") is not None
        ]
        placement_level = (diagnostic or {}).get("estimated_level", "")
        practice_level = placement_level if placement_level in {"A1", "A2", "B1", "B2", "C1"} else "A1"
        # A general placement test does not measure pronunciation. Keep the
        # displayed pronunciation status independent, while using placement
        # only as a provisional content-difficulty starting point.
        level = "发音观察中" if pronunciation_scores else "待语音评估"
        accuracy = (sum(pronunciation_scores) / len(pronunciation_scores)) / 100 if pronunciation_scores else None
        total = recent_total
        status = f"已积累 {len(pronunciation_scores)} 次可靠发音分析，继续观察趋势" if pronunciation_scores else "尚未获得可靠的发音分析记录"
        measurement_note = "跟读会录音并进行本地音素分析；只提示置信度较高的发音问题，证据不足时不显示评分；不会把完成跟读当成发音掌握。"
    elif skill == "speaking":
        measurement_note = "录音会在本机转写；回答与示范句或认可变体匹配时才进行音素分析。开放表达没有可靠对照句时不会硬判发音分数。Emma 会用中文指出值得优先练习的声音。"
    return {
        "skill": skill,
        "label_zh": SKILLS[skill],
        "estimated_level": level,
        "accuracy": round(accuracy * 100) if accuracy is not None else None,
        "evidence_count": total,
        "practice_attempts": recent_total,
        "status_zh": status,
        "measurement_note_zh": measurement_note,
        **({"practice_level": practice_level} if skill == "pronunciation" else {}),
    }


def recommended_level(snapshot: dict[str, Any]) -> str:
    level = snapshot.get("practice_level", snapshot["estimated_level"])
    return level if level in {"A1", "A2", "B1", "B2", "C1"} else "A1"


def build_practice(skill: str, snapshot: dict[str, Any], evidence: list[dict[str, Any]]) -> dict[str, Any]:
    if skill not in BANK:
        raise KeyError("不支持的专项能力")
    level = recommended_level(snapshot)
    # When the learner has repeated, verified evidence for a known pattern,
    # prioritize a task that directly rehearses that pattern before generic drills.
    recurring_tags: dict[str, int] = {}
    if skill == "writing":
        for record in active_error_evidence(evidence):
            tag = str(record.get("_error_tag") or "")
            recurring_tags[tag] = recurring_tags.get(tag, 0) + 1
    else:
        for record in evidence:
            if record.get("correct") is False and record.get("skill") == skill:
                for tag in record.get("error_tags", []):
                    recurring_tags[str(tag)] = recurring_tags.get(str(tag), 0) + 1
    level_order = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5}
    targeted = [
        item for item in BANK[skill]
        if item.get("target_error_tag")
        and recurring_tags.get(str(item["target_error_tag"]), 0) >= 2
        and level_order.get(item["level"], 99) <= level_order.get(level, 1)
    ]
    pronunciation_focus: dict[str, str] | None = None
    if skill == "pronunciation":
        phone_counts: dict[str, int] = {}
        phone_tips: dict[str, str] = {}
        for record in evidence:
            assessment = record.get("pronunciation")
            if record.get("skill") not in {"speaking", "pronunciation"} or not has_reliable_pronunciation_score(assessment):
                continue
            seen: set[str] = set()
            for issue in assessment.get("issues", []):
                if not isinstance(issue, dict):
                    continue
                phone = str(issue.get("expected_phone") or issue.get("expected") or "").strip()
                if phone in PRONUNCIATION_TARGETS and phone not in seen:
                    phone_counts[phone] = phone_counts.get(phone, 0) + 1
                    phone_tips[phone] = str(issue.get("tip_zh") or PRONUNCIATION_TARGETS[phone]["tip_zh"])
                    seen.add(phone)
        repeated_phones = [phone for phone, count in phone_counts.items() if count >= 2]
        if repeated_phones:
            phone = max(repeated_phones, key=lambda value: phone_counts[value])
            pronunciation_focus = {**PRONUNCIATION_TARGETS[phone], "phone": phone, "tip_zh": phone_tips[phone]}
    if pronunciation_focus:
        targeted_item = {
            "id": pronunciation_focus["id"],
            "level": level,
            "kind": "repeat",
            "prompt": f"Listen, then repeat the word “{pronunciation_focus['word']}”. Focus on /{pronunciation_focus['phone']}/.",
            "audio_text": pronunciation_focus["word"],
            "answer": pronunciation_focus["word"],
            "target_phone": pronunciation_focus["phone"],
            "feedback_zh": pronunciation_focus["tip_zh"],
        }
        targeted = [targeted_item]
    # Prefer the most challenging targeted task that remains within the learner's
    # independently estimated level; never jump to advanced material because of a tag. 
    targeted.sort(key=lambda item: level_order.get(item["level"], 0), reverse=True)
    candidates = [item for item in BANK[skill] if item["level"] == level]
    item = targeted[0] if targeted else (candidates[snapshot.get("practice_attempts", 0) % len(candidates)] if candidates else BANK[skill][0])
    public = {key: value for key, value in item.items() if key not in {"answer", "accepted", "target_error_tag", "target_phone"}}
    if skill == "listening":
        # The transcript is rendered as audio by a protected endpoint, never
        # included in the browser payload where it would reveal the answer.
        public.pop("audio_text", None)
    return {
        "skill": skill,
        "skill_zh": SKILLS[skill],
        "level": level,
        "level_reason_zh": "根据这项能力的诊断结果和近期练习表现动态选择；证据不足时先从基础任务开始。",
        "item": public,
        "focus_reason_zh": (
            "根据你近期多次出现的同类问题，先安排针对性强化。"
            if targeted else "根据当前能力水平与练习进度安排本次任务。"
        ),
        "mastery": snapshot,
        "mastery_rule_zh": "至少结合多次练习与不同情境的表现判断；单次答对不会直接判定掌握。",
    }


def get_item(skill: str, item_id: str) -> dict[str, Any]:
    if skill not in BANK:
        raise KeyError("不支持的专项能力")
    item = next((entry for entry in BANK[skill] if entry["id"] == item_id), None)
    if item is None and skill == "pronunciation":
        item = next(
            (
                {
                    "id": target["id"],
                    "level": "A1",
                    "kind": "repeat",
                    "prompt": f"Listen, then repeat the word “{target['word']}”.",
                    "audio_text": target["word"],
                    "answer": target["word"],
                    "feedback_zh": target["tip_zh"],
                }
                for target in PRONUNCIATION_TARGETS.values()
                if target["id"] == item_id
            ),
            None,
        )
    if item is None:
        raise KeyError("专项练习题目不存在")
    return dict(item)


def expected_speech_texts(skill: str, item_id: str) -> list[str]:
    item = get_item(skill, item_id)
    primary = item.get("audio_text") if item["kind"] == "repeat" else item.get("answer")
    primary = str(primary or item.get("answer") or item.get("audio_text") or "")
    candidates = [primary, *[str(value) for value in item.get("accepted", [])]]
    return list(dict.fromkeys(value.strip() for value in candidates if value.strip()))


def normalize_spoken_answer(value: str) -> str:
    import re
    value = value.casefold().replace("’", "'").replace("'", "")
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    return " ".join(value.split())

def evaluate(skill: str, item_id: str, answer: str) -> dict[str, Any]:
    if skill not in BANK:
        raise KeyError("不支持的专项能力")
    item = get_item(skill, item_id)
    normalized = " ".join(answer.casefold().strip().split())
    if not normalized:
        raise ValueError("请先完成这道练习")
    error_tags: list[str] = []
    feedback_override: str | None = None
    if item["kind"] == "write_text":
        if "accepted" in item:
            correct = normalized in item["accepted"]
            if not correct:
                return {
                    "correct": None,
                    "needs_review": True,
                    "feedback_zh": "你的句子和示范句不完全一样，但写作可以有不同的正确表达。这道题暂时无法可靠判断语义，这次先不判错，也不计入能力评分。",
                    "correct_answer": item.get("accepted", [""])[0],
                    "skill": skill,
                }
        elif item_id == "write-a1-want-to-01":
            import re
            missing_to = bool(re.search(r"\bwant\s+(?!to\b)[a-z]+\b", normalized))
            has_target_structure = bool(re.search(r"\bwant\s+to\s+[a-z]+\b", normalized))
            if missing_to:
                correct = False
                error_tags.append("writing-want-to-infinitive")
            elif has_target_structure:
                correct = True
            else:
                return {
                    "correct": None,
                    "needs_review": True,
                    "feedback_zh": "这句话暂时没有出现足够明确的 want to 结构，不能可靠判断是否掌握；这次不判错，也不计入能力评分。",
                    "skill": skill,
                }
        elif item_id in {"write-b2-01", "write-c1-01"}:
            # Reuse the exact clause-level validator used by story transfer tasks.
            # A target connector without two complete clauses is uncertain, not correct.
            from . import learning
            tag = "writing-although-contrast" if item_id == "write-b2-01" else "writing-whereas-contrast"
            checked = learning.evaluate_transfer(
                {"transfer_tag": tag, "feedback_zh": item["feedback_zh"]},
                answer,
            )
            if checked["correct"] is None:
                return {
                    "correct": None,
                    "needs_review": True,
                    "feedback_zh": checked["feedback_zh"],
                    "skill": skill,
                }
            correct = bool(checked["correct"])
            error_tags.extend(checked.get("error_tags", []))
            if not correct:
                feedback_override = checked["feedback_zh"]
        else:
            words = normalized.split()
            correct = len(words) >= int(item.get("min_words", 1)) and all(term in words for term in item.get("required_terms", []))
            if not correct and item_id == "write-a1-02":
                error_tags.append("writing-basic-sentence")
    elif item["kind"] in {"repeat", "speak_response"}:
        primary = item.get("audio_text") if item["kind"] == "repeat" else item.get("answer")
        accepted = [primary or item.get("answer", ""), *item.get("accepted", [])]
        correct = normalize_spoken_answer(answer) in {normalize_spoken_answer(str(value)) for value in accepted if value}
        if item["kind"] == "speak_response" and not correct:
            return {
                "correct": None,
                "needs_review": True,
                "feedback_zh": "我已经听到你的表达，但它不在这道题的示范说法中。自然口语不必和范例一字不差；这次先不判错，也不计入能力评分。",
                "correct_answer": item.get("answer", ""),
                "skill": skill,
            }
    else:
        correct = normalized == item["answer"].casefold()
    return {
        "correct": correct,
        "feedback_zh": feedback_override or (item["feedback_zh"] if correct else ("这次识别到的表达与目标意思不太一致。可以再想一想，换一种自然说法。" if item["kind"] == "speak_response" else "没关系，我们再试一次。先看清题目中的关键词，再慢慢完成。")),
        "correct_answer": item.get("answer", item.get("audio_text", item.get("accepted", [""])[0] if item["kind"] == "write_text" else "")),
        "skill": skill,
        **({"error_tags": error_tags} if error_tags else {}),
    }
