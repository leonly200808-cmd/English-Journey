"""Evidence-backed recurring error insights for the learner practice studio.

Only explicit, deterministic writing-rule tags and reliable phoneme assessments
are promoted to recurring weak points. Uncertain open-ended speech is excluded.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

PATTERN_LABELS: dict[str, dict[str, str]] = {
    "writing-basic-sentence": {
        "label_zh": "基础句子结构：I live in…",
        "description_zh": "检查主语、动词和地点表达是否组成完整句子。",
        "domain": "written",
        "skill": "writing",
    },
    "writing-want-to-infinitive": {
        "label_zh": "want to + 动词原形",
        "description_zh": "表达“想做某事”时，在 want 后补上 to，再接动词原形。",
        "domain": "written",
        "skill": "writing",
    },
    "writing-although-contrast": {
        "label_zh": "让步表达：although",
        "description_zh": "练习用 although 连接让步关系，并写出完整句子。",
        "domain": "written",
        "skill": "writing",
    },
    "writing-whereas-contrast": {
        "label_zh": "对比表达：whereas",
        "description_zh": "练习用 whereas 清楚对照两个事实或观点。",
        "domain": "written",
        "skill": "writing",
    },
}


def build_error_insights(evidence: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate only verified recurring writing structures and reliable speech sounds."""
    grouped: dict[str, dict[str, Any]] = {}

    def add(key: str, metadata: dict[str, Any], record: dict[str, Any]) -> None:
        item = grouped.setdefault(key, {
            **metadata,
            "evidence_count": 0,
            "last_seen": "",
            "tips": [],
        })
        item["evidence_count"] += 1
        timestamp = str(record.get("created_at") or "")
        if timestamp > item["last_seen"]:
            item["last_seen"] = timestamp
        tip = str(metadata.get("tip_zh") or "")
        if tip and tip not in item["tips"]:
            item["tips"].append(tip)

    for record in evidence:
        if record.get("correct") is not False:
            continue
        for tag in record.get("error_tags", []):
            metadata = PATTERN_LABELS.get(str(tag))
            if not metadata:
                continue
            if record.get("skill") and record.get("skill") != metadata["skill"]:
                continue
            if metadata["domain"] == "written":
                # A writing rule must be supported by written output, never a
                # transcript or a recognition-only task.
                from .skill_practice import evidence_modality
                if evidence_modality(record) != "written":
                    continue
            add("pattern:" + str(tag), {"pattern_tag": str(tag), **metadata}, record)

    # A pronunciation issue is counted only when the local phoneme assessment
    # explicitly marks the complete analysis reliable.
    for record in evidence:
        assessment = record.get("pronunciation")
        if not isinstance(assessment, dict) or not assessment.get("reliable"):
            continue
        # One recording contributes at most one vote per phoneme, even if the
        # sound appears in several words in the same sentence.
        seen_in_record: set[str] = set()
        for issue in assessment.get("issues", []):
            if not isinstance(issue, dict):
                continue
            phone = str(issue.get("expected_phone") or issue.get("expected") or "").strip()
            if not phone:
                continue
            key = "phoneme:" + phone.casefold()
            if key in seen_in_record:
                continue
            seen_in_record.add(key)
            add(key, {
                "label_zh": f"发音音素 /{phone}/",
                "description_zh": "在不同单词中留意这个声音；只依据可靠的本地音素分析提示。",
                "domain": "spoken",
                "skill": "pronunciation",
                "tip_zh": str(issue.get("tip_zh") or ""),
            }, record)

    items = sorted(
        grouped.values(),
        key=lambda item: (-item["evidence_count"], item["label_zh"]),
    )
    for item in items:
        item["status_zh"] = "反复出现，建议重点强化" if item["evidence_count"] >= 2 else "首次观察，继续收集证据"
        item["tips"] = item["tips"][:3]
    return {
        "recurring_errors": [item for item in items if item["evidence_count"] >= 2],
        "watching": [item for item in items if item["evidence_count"] == 1],
        "note_zh": "只展示有明确规则或可靠发音分析支持的问题；开放式口语和无法确认的表达不会被猜测成错误。",
    }
